"""Collect GA/MA per-generation best-fitness histories for genuine convergence plots."""
from pathlib import Path
import argparse,csv,random,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.ga import solve as solve_ga
from src.ma import solve as solve_ma
from src.board import check_tour_feasibility

def main():
    p=argparse.ArgumentParser();p.add_argument('--sizes',nargs='+',type=int,default=[5,6,8]);p.add_argument('--trials',type=int,default=3);p.add_argument('--population',type=int,default=50);p.add_argument('--generations',type=int,default=200);p.add_argument('--start',nargs=2,type=int,default=[0,0]);a=p.parse_args()
    out=ROOT/'experiments'/'results';out.mkdir(parents=True,exist_ok=True)
    path=out/'m5_convergence_history.csv';rows=[]
    for n in a.sizes:
      start=tuple(a.start);ok,why=check_tour_feasibility(n,start=start,closed=False)
      if not ok: print(f'Skip n={n}: {why}');continue
      for name,solver in [('GA',solve_ga),('MA',solve_ma)]:
       for run in range(1,a.trials+1):
        seed=42000+n*100+run;random.seed(seed)
        result=solver(n=n,start=start,population_size=a.population,generations=a.generations)
        hist=list(result.fitness_history)
        if not hist: raise RuntimeError(f'{name} returned no fitness history for n={n}, run={run}')
        for gen,fit in enumerate(hist,1):rows.append({'algorithm':name,'board_size':n,'start_position':str(start),'seed':seed,'run_id':run,'generation':gen,'best_fitness':fit,'target_fitness':n*n-1,'success':result.success})
        print(f'{name} n={n} run={run}: success={result.success}, generations={len(hist)}, best={max(hist)}')
    if not rows:raise SystemExit('No histories collected')
    with path.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    for n in sorted({r['board_size'] for r in rows}):
      fig,ax=plt.subplots(figsize=(9,5))
      for alg in ('GA','MA'):
       series=[r for r in rows if r['board_size']==n and r['algorithm']==alg]
       if not series:continue
       byrun={}
       for r in series:byrun.setdefault(r['run_id'],[]).append((int(r['generation']),float(r['best_fitness'])))
       maxlen=max(map(len,byrun.values()));means=[]
       for i in range(maxlen):
        vals=[v[i][1] for v in byrun.values() if i<len(v)]
        means.append(sum(vals)/len(vals))
       ax.plot(range(1,len(means)+1),means,label=alg)
      ax.axhline(n*n-1,linestyle='--',label='Complete-tour fitness')
      ax.set_xlabel('Generation');ax.set_ylabel('Best fitness (visited moves)');ax.set_title(f'GA vs MA convergence - {n}×{n}');ax.grid(True,alpha=.3);ax.legend()
      fig.tight_layout();fig.savefig(out/f'm5_convergence_n{n}.png',dpi=180);plt.close(fig)
    print(f'Saved raw histories to {path}')
if __name__=='__main__':main()
