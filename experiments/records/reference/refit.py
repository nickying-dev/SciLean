"""Optional validation refit for the equal-parameter ablation. No generator required."""
from pathlib import Path
import torch
from torch import nn
import selector as ref

WIDTH = (10,46,44,44,45,1)


class MLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers=nn.ModuleList(nn.Linear(i,j) for i,j in zip(WIDTH,WIDTH[1:]))
    def forward(self,x,adj,ids):
        h=x[ids]
        for layer in self.layers[:-1]:
            h=layer(h).relu()
        return self.layers[-1](h).flatten()


def fit(factory, seed, orders, batches, valid, vb):
    torch.manual_seed(seed)
    model = factory()
    assert sum(p.numel() for p in model.parameters())==6625
    opt = torch.optim.AdamW(model.parameters(), lr=.003, weight_decay=.01)
    history = []
    for order in orders:
        model.train()
        for i in order:
            x,adj,ids,y,w = batches[i]
            pred = model(x,adj,ids)
            losses = nn.functional.binary_cross_entropy_with_logits(
                pred,y,pos_weight=torch.tensor(20.),reduction='none')
            loss = (w*losses).sum()/w.sum()
            opt.zero_grad()
            loss.backward()
            opt.step()
        with torch.no_grad():
            history.append(ref.evaluate(model,valid,vb))
    # First epoch attaining maximal reference recovery by the top four scores.
    primary = max(range(len(orders)),key=lambda i:history[i][1][1])
    alternative = max(range(len(orders)),key=lambda i:history[i][2][1])
    print(factory.__name__,seed,'epoch',primary+1,'(hits,recovered) by Jaccard,score,coverage:',
          history[primary], 'alternative epoch', alternative+1,history[alternative][2])
    return primary+1,history[primary][1],history[primary][2]


def main():
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    train,valid = ref.read_graphs()
    tb,vb = ref.batches(train),ref.batches(valid)
    targets = {MLP:[(6,(158,224),(158,228)),(3,(159,226),(157,228))],
               ref.Selector:[(9,(159,228),(161,234)),(10,(162,233),(161,234))]}
    for j,seed in enumerate(ref.SEEDS):
        torch.manual_seed(seed)
        ref.Selector()  # Both architectures follow the same GNN batch order.
        orders=[torch.randperm(len(tb)).tolist() for _ in range(12)]
        for factory in targets:
            result=fit(factory,seed,orders,tb,valid,vb)
            if result!=targets[factory][j]:
                print('Difference from published table. Reference:',targets[factory][j])


if __name__=='__main__':
    main()
