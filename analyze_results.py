import sys, csv, json, collections, statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'.deps'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
NAMES={'random':'Random','static':'Fixed relevance','reconstruction':'Reconstruction','trace':'Task trace','margin':'Margin feedback'}
COLORS={'random':'#8b8b8b','static':'#bd7620','reconstruction':'#408f73','trace':'#3163ad','margin':'#bc3c68'}
def main():
    rows=list(csv.DictReader((ROOT/'results/metrics.csv').open()))
    assert len(rows)==1326, 'Analysis requires a completed default run.'
    keys=[tuple(r[k] for k in ['dataset','seed','bits','snr','loss','policy','tokens']) for r in rows]
    assert len(set(keys))==1326, 'Duplicate or missing experimental conditions.'
    groups=collections.defaultdict(list)
    for r in rows:
        key=(r['dataset'],int(r['bits']),int(r['snr']),float(r['loss']),r['policy'],int(r['tokens']))
        groups[key].append(float(r['accuracy'])*100)
    summary=[]
    for k,v in groups.items():
        assert len(v)==3, 'Every condition must have three seeds.'
        summary.append(dict(zip(['dataset','bits','snr','loss','policy','tokens'],k),mean=statistics.mean(v),sd=statistics.stdev(v),seeds=len(v)))
    (ROOT/'results/summary.json').write_text(json.dumps(summary,indent=2))
    def stat(d,b,s,l,p,k):
        a=groups[(d,b,s,l,p,k)];return statistics.mean(a),statistics.stdev(a)
    paper=ROOT/'paper'; fig=paper/'figures'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
    f,axes=plt.subplots(1,2,figsize=(9.3,3.15))
    for ax,d in zip(axes,['mnist','fashion']):
        for p in NAMES:
            a=np.array([stat(d,8,8,0,p,k) for k in range(13)]); x=np.arange(13)*(37 if p=='margin' else 33)
            ax.plot(x,a[:,0],label=NAMES[p],color=COLORS[p],lw=1.8)
            ax.fill_between(x,a[:,0]-a[:,1],a[:,0]+a[:,1],color=COLORS[p],alpha=.10)
        ax.set(title='MNIST' if d=='mnist' else 'Fashion-MNIST',xlabel='Payload + logical control bits',ylabel='Accuracy (%)',ylim=(15 if d=='mnist' else 35,95 if d=='mnist' else 86)); ax.grid(alpha=.18)
    axes[1].legend(fontsize=8,loc='lower right');f.tight_layout();f.savefig(fig/'budget.pdf');f.savefig(fig/'budget.png',dpi=180);plt.close(f)
    f,axes=plt.subplots(1,2,figsize=(9.3,2.9))
    for ax,d in zip(axes,['mnist','fashion']):
        for p in ['static','trace','margin']:
            a=np.array([stat(d,8,s,0,p,4) for s in [0,4,8]])
            ax.errorbar([0,4,8],a[:,0],yerr=a[:,1],marker='o',capsize=3,label=NAMES[p],color=COLORS[p])
        ax.set(title='MNIST' if d=='mnist' else 'Fashion-MNIST',xlabel=r'$E_b/N_0$ (dB)',ylabel='Accuracy at 4 remote tokens (%)',xticks=[0,4,8]);ax.grid(alpha=.18)
    axes[1].legend(fontsize=8);f.tight_layout();f.savefig(fig/'channel.pdf');plt.close(f)
    lines=[r'\begin{tabular}{lrrrr}',r'\toprule',r'Policy & $k=2$ & $k=4$ & $k=6$ & $k=12$\\',r'\midrule']
    for d in ['mnist','fashion']:
        lines.append(r'\multicolumn{5}{l}{\textbf{'+('MNIST' if d=='mnist' else 'Fashion-MNIST')+r'}}\\')
        for p in NAMES:
            cells=[f'{stat(d,8,8,0,p,k)[0]:.2f}'+r'\scriptsize$\pm$'+f'{stat(d,8,8,0,p,k)[1]:.2f}' for k in [2,4,6,12]]
            lines.append(NAMES[p]+' & '+' & '.join(cells)+r'\\')
    lines += [r'\bottomrule',r'\end{tabular}']; (paper/'main_table.tex').write_text('\n'.join(lines))
    lines=[]
    for d in ['mnist','fashion']:
        for b,s,l,policies in [(8,8,0,list(NAMES)),(4,8,0,['static','trace','margin']),(8,4,0,['static','trace','margin']),(8,0,0,['static','trace','margin']),(8,8,.2,['static','trace','margin'])]:
            lines += [r'\begin{table*}[t]\centering\scriptsize',r'\setlength{\tabcolsep}{3.4pt}',r'\begin{tabular}{l'+'r'*13+'}',r'\toprule','Policy & '+' & '.join(map(str,range(13)))+r'\\\midrule']
            for p in policies:
                lines.append(NAMES[p]+' & '+' & '.join(f'{stat(d,b,s,l,p,k)[0]:.2f}' for k in range(13))+r'\\')
            lines += [r'\bottomrule\end{tabular}',r'\caption{'+f'{d.upper()}, {b}-bit coefficients, $E_b/N_0={s}$ dB, erasure probability {l}. Mean accuracy (\\%) over three seeds for every remote-token budget $k=0,\\ldots,12$.'+r'}\end{table*}']
    (paper/'complete_tables.tex').write_text('\n'.join(lines))
    lines=[r'\begin{tabular}{llrrr}\toprule',r'Data & Setting & Fixed & Trace & Margin\\\midrule']
    for d in ['mnist','fashion']:
        for b,s,l,label in [(8,8,0,'8 bit, 8 dB'),(4,8,0,'4 bit, 8 dB'),(8,4,0,'8 bit, 4 dB'),(8,0,0,'8 bit, 0 dB'),(8,8,.2,r'20\% erasures')]:
            cells=[f'{stat(d,b,s,l,p,4)[0]:.2f}' for p in ['static','trace','margin']]
            lines.append(('MNIST' if d=='mnist' else 'Fashion')+' & '+label+' & '+' & '.join(cells)+r'\\')
    lines +=[r'\bottomrule\end{tabular}'];(paper/'robust_table.tex').write_text('\n'.join(lines))
    lines=[r'\begin{tabular}{llrrrr}\toprule',r'Data & Budget & Trace 8 & Margin 8 & Trace 4 & Margin 4\\\midrule']
    for d in ['mnist','fashion']:
        for budget in [68,132,198,264]:
            cells=[]
            for p,b in [('trace',8),('margin',8),('trace',4),('margin',4)]:
                k=min(12,budget//(4*b+1+(4 if p=='margin' else 0)))
                cells.append(f'{stat(d,b,8,0,p,k)[0]:.2f} ({k})')
            lines.append(('MNIST' if d=='mnist' else 'Fashion')+' & '+str(budget)+' & '+' & '.join(cells)+r'\\')
    lines +=[r'\bottomrule\end{tabular}'];(paper/'equal_bit_table.tex').write_text('\n'.join(lines))
    for d in ['mnist','fashion']:
        for k in [2,4,6]:
            diff=np.array(groups[(d,8,8,0,'margin',k)])-np.array(groups[(d,8,8,0,'trace',k)])
            print(d,k,'margin-trace pp',diff.mean(),diff.std(ddof=1),'t95 halfwidth',4.303*diff.std(ddof=1)/np.sqrt(3))
    print('row count',len(rows),'groups',len(groups))
if __name__=='__main__':main()
