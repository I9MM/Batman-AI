"""Collect GA/MA per-generation best-fitness histories for genuine convergence plots."""
from pathlib import Path
import argparse,csv,random,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.ga import solve as solve_ga
from src.ma import solve as solve_ma
from src.board import check_tour_feasibility

def _mean_curve(rows,n,alg):
    byrun={}
    for r in rows:
        if int(r['board_size'])==n and r['algorithm']==alg:byrun.setdefault(r['run_id'],[]).append(float(r['best_fitness']))
    if not byrun:return byrun,[]
    maxlen=max(map(len,byrun.values()))
    means=[sum(v[i] for v in byrun.values() if i<len(v))/sum(1 for v in byrun.values() if i<len(v)) for i in range(maxlen)]
    return byrun,means

def plot_histories(rows,out):
    """Per board size: GA vs MA together, GA alone (0-200), MA alone (zoomed 0-10)."""
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    colors={'GA':'#1f77b4','MA':'#ff7f0e'}
    for n in sorted({int(r['board_size']) for r in rows}):
      fig,axs=plt.subplots(1,3,figsize=(16,4.6))
      for alg in ('GA','MA'):
        byrun,means=_mean_curve(rows,n,alg)
        if not means:continue
        axs[0].plot(range(1,len(means)+1),means,color=colors[alg],label=f'{alg} (mean of runs)')
        ax=axs[1] if alg=='GA' else axs[2]
        for k,(rid,vals) in enumerate(sorted(byrun.items())):
          ax.plot(range(1,len(vals)+1),vals,marker='o' if alg=='MA' else None,ms=4,alpha=.85,label=f'run {rid}')
        ax.set_xlim(0,max(200,len(means)) if alg=='GA' else 10)
        ax.set_title(f'{alg} alone - {n}×{n}' + (' (zoomed to generations 0-10)' if alg=='MA' else ''))
      axs[0].set_title(f'GA vs MA convergence - {n}×{n}')
      for ax in axs:
        ax.axhline(n*n-1,linestyle='--',color='grey',label='Complete-tour fitness')
        ax.set_xlabel('Generation');ax.set_ylabel('Best fitness (valid moves)');ax.grid(True,alpha=.3);ax.legend(fontsize=8)
      fig.tight_layout();fig.savefig(out/f'm5_convergence_n{n}.png',dpi=180);plt.close(fig)

def main():
    p=argparse.ArgumentParser();p.add_argument('--sizes',nargs='+',type=int,default=[5,6,8]);p.add_argument('--trials',type=int,default=3);p.add_argument('--population',type=int,default=50);p.add_argument('--generations',type=int,default=200);p.add_argument('--start',nargs=2,type=int,default=[0,0]);p.add_argument('--plot-only',action='store_true',help='redraw the plots from the saved CSV');a=p.parse_args()
    out=ROOT/'experiments'/'results';out.mkdir(parents=True,exist_ok=True)
    path=out/'m5_convergence_history.csv';rows=[]
    if a.plot_only:
      with path.open(encoding='utf-8') as f:plot_histories(list(csv.DictReader(f)),out)
      print('Plots redrawn from',path);return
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
    plot_histories(rows,out)
    print(f'Saved raw histories to {path}')
if __name__=='__main__':main()
