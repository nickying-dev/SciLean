module
public meta import Lean
public meta section

namespace SciLean
open Lean Elab Meta Tactic

/- The search procedure evaluates each list on a saved copy of the same goal.
   Only theorem names from the current module are resolved. The caller provides
   no tactic code. Failed attempts restore the goals and the message log. -/

private def saved (action : TacticM α) : TacticM α := do
  let parent ← Tactic.saveState
  try action
  finally parent.restore (restoreInfo := true)

private def resolve (present : List (String × Name)) (name : String) : TacticM String := do
  let some n := present.lookup name | throwError "not a prefix theorem: {name}"
  let readable := "_root_." ++ (privateToUserName n).toString
  let actual ← resolveGlobalConstNoOverloadCore readable.toName
  if actual != n then throwError "ambiguous candidate: {name}"
  return readable

-- Use only definitions in the trusted current module.
private def localDefs : TacticM (List String) := withMainContext do
  let t ← instantiateMVars (← getMainTarget)
  let full ← mkForallFVars ((← getLCtx).getFVarIds.map mkFVar) t
  let env ← getEnv
  let mut names := []
  for n in full.getUsedConstants do
    if let some (.defnInfo _) := env.constants.map₂.find? n then
      let s := (privateToUserName n).toString
      if !s.contains '«' && !s.contains "._" && !s.contains ".inst" && s.length ≤ 128 then
        names := ("_root_." ++ s) :: names
  return ((names.mergeSort (· < ·)).take 4)

private def graphSearch (present : List (String × Name)) (names steps : String) :
    TacticM (Option String × Array Json) := do
  let labels ← (if names.isEmpty then [] else names.splitOn "|").mapM (resolve present)
  let enabled := steps.splitOn "|"
  let ls := String.intercalate ", " labels
  let ds ← localDefs
  let mut scripts : List (String × String) := [
    ("simp_all", "simp_all [" ++ ls ++ "] <;> first | omega | grind"),
    ("elim", "solve_by_elim (maxDepth := 4) [" ++ ls ++ "]"),
    ("grind", "grind [" ++ ls ++ "]"),
    ("unfold", "simp [" ++ String.intercalate ", " (ds ++ labels) ++ "] at * <;> first | ring | linarith | grind")]
  for a in labels do
    scripts := scripts ++ [
      ("apply", "(apply " ++ a ++ " <;> first | solve_by_elim (maxDepth := 3) [" ++ ls ++ "] | grind)"),
      ("simp_only", "simp only [" ++ a ++ "] at * <;> first | simp_all | grind")]
  let mut events := #[]
  for (kind, source) in scripts do
    if !enabled.contains kind then continue
    let limit := 24000000
    let start ← IO.monoNanosNow
    let init ← IO.getNumHeartbeats
    let flag ← saved <| tryCatchRuntimeEx
      (Core.withCurrHeartbeats <| withTheReader Core.Context ({ · with maxHeartbeats := limit }) do
        let .ok stx := Parser.runParserCategory (← getEnv) `tactic source
          | return "parse"
        let (_, msgs) ← withCapturedMessages <| withoutRecover <| evalTactic stx
        if hasErrorMessages msgs || !(← getUnsolvedGoals).isEmpty then return "open"
        done
        return "closed")
      (fun ex => pure <| if ex.isRuntime then "resource" else "error")
    let hb := (← IO.getNumHeartbeats) - init
    let dt := (← IO.monoNanosNow) - start
    let ok := flag == "closed"
    events := events.push (Json.mkObj [("kind", toJson kind), ("source", toJson source),
      ("ns", toJson dt), ("used", toJson hb), ("limit", toJson limit),
      ("flag", toJson flag), ("closed", toJson ok)])
    if ok then return (some ("by\n  " ++ source), events)
  return (none, events)

/-- Try the six families of tactics in their experimental order, then replay
    the first successful tactic on the original goal. The two optional
    arithmetic tactics in the unfolding template require Mathlib. -/
elab "scilean_search" args:str : tactic => do
  let .ok names := Json.parse args.getString >>= fromJson? (α := List String)
    | throwError "expected a JSON list of theorem names"
  if names.length > 4 || names.eraseDups != names || names.any (·.contains '|') then
    throwError "expected at most four distinct theorem names"
  let present := (← getEnv).constants.map₂.toList.filterMap fun (n, ci) =>
    match ci with
    | .thmInfo _ => some (n.toString, n)
    | _ => none
  let (proof, _) ← saved (graphSearch present (String.intercalate "|" names)
    "simp_all|elim|grind|unfold|apply|simp_only")
  let some term := proof | throwError "no list tactic closed the goal"
  let .ok tac := Parser.runParserCategory (← getEnv) `tactic (term.drop 5).toString
    | throwError "could not parse the successful tactic"
  evalTactic tac
  done

end SciLean
