import SciLean

def Twice (n : Nat) : Nat := n + n

theorem twice_eq (n : Nat) : Twice n = n + n := rfl

theorem add_bound (n : Nat) (h : n ≤ 5) : n + n ≤ 10 := by
  omega

example (n : Nat) (h : n ≤ 5) : Twice n ≤ 10 := by
  scilean_search "[\"twice_eq\", \"add_bound\"]"
