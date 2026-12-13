"""Descriptive M5 statistics and additional plots for the benchmark CSV."""
from pathlib import Path
import argparse, csv, math, statistics
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
DEFAULT=ROOT/"experiments"/"results"/"m5_algorithm_benchmark.csv"
OUT=ROOT/"experiments"/"results"

def wilson(successes,n,z=1.96):
    if n==0:return (float('nan'),float('nan'))
    p=successes/n; den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*math.sqrt((p*(1-p)/n)+(z*z/(4*n*n)))/den
    return max(0,center-half),min(1,center+half)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input',type=Path,default=DEFAULT); args=ap.parse_args()
    with args.input.open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
    if not rows: raise SystemExit('No benchmark rows found')
    groups=defaultdict(list)
    for r in rows: groups[(r['algorithm'],int(r['board_size']))].append(r)
    summary=[]
    for (alg,n),items in sorted(groups.items()):
        times=[float(x['execution_time']) for x in items]
        cov=[float(x['coverage_percentage']) for x in items]
        succ=sum(str(x['success']).lower()=='true' for x in items)
        lo,hi=wilson(succ,len(items))
        its=[int(x['iterations']) for x in items]
        summary.append({'algorithm':alg,'board_size':n,'runs':len(items),'successes':succ,
          'success_rate':succ/len(items),'success_wilson95_low':lo,'success_wilson95_high':hi,
          'mean_time_seconds':statistics.mean(times),'median_time_seconds':statistics.median(times),
          'std_time_seconds':statistics.stdev(times) if len(times)>1 else 0.0,
          'min_time_seconds':min(times),'max_time_seconds':max(times),
          'mean_iterations_or_generations':statistics.mean(its),
          'mean_coverage_percentage':statistics.mean(cov)})
    OUT.mkdir(parents=True,exist_ok=True)
    dest=OUT/'m5_extended_summary.csv'
    with dest.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
    labels=[]; data=[]
    for key,items in sorted(groups.items(),key=lambda x:(x[0][1],x[0][0])):
        labels.append(f'{key[0]}\nn={key[1]}');data.append([float(x['execution_time']) for x in items])
        fig, ax = plt.subplots(
            figsize=(max(10, min(len(labels) * 0.6, 14)), 5),
            dpi=100
        )
        ax.boxplot(data, showmeans=True)
    ax.set_xticks(range(1,len(labels)+1),labels,rotation=55,ha='right',fontsize=8)
    ax.set_ylabel('Execution time (seconds)');ax.set_title('M5 Runtime Distribution by Algorithm and Board Size');ax.grid(axis='y',alpha=.3)
    fig.tight_layout()
    fig.savefig(OUT / 'm5_runtime_boxplot.png', dpi=100)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 6), dpi=100)
    algs=sorted({x['algorithm'] for x in summary})
    for alg in algs:
        pts=[x for x in summary if x['algorithm']==alg]
        xs=[x['board_size'] for x in pts];ys=[x['success_rate'] for x in pts]
        low=[y-x['success_wilson95_low'] for y,x in zip(ys,pts)]
        high=[x['success_wilson95_high']-y for y,x in zip(ys,pts)]
        ax.errorbar(xs,ys,yerr=[low,high],marker='o',capsize=3,label=alg)
    ax.set_ylim(-.05,1.05);ax.set_xlabel('Board size (n × n)');ax.set_ylabel('Success rate');ax.set_title('Success Rate with 95% Wilson Intervals');ax.grid(True,alpha=.3);ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / 'm5_success_wilson_intervals.png', dpi=100)
    plt.close(fig)
    print(f'Wrote {dest}, runtime boxplot, and success interval plot')
if __name__=='__main__':main()
