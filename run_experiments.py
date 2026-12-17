"""Receiver-directed quantized patch acquisition. No test labels in policies."""
import os
for key in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']: os.environ[key]='1'
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'.deps'))
import argparse, gzip, json, time, platform, csv, math
import numpy as np
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from threadpoolctl import threadpool_limits
threadpool_limits(1)

def load(dataset):
    p=ROOT/'data'/dataset
    def read(name,offset): return np.frombuffer(gzip.decompress((p/name).read_bytes()),dtype=np.uint8,offset=offset).copy()
    return (read('train-images-idx3-ubyte.gz',16).reshape(-1,28,28)/255.,read('train-labels-idx1-ubyte.gz',8),read('t10k-images-idx3-ubyte.gz',16).reshape(-1,28,28)/255.,read('t10k-labels-idx1-ubyte.gz',8))

def patches(x): return x.reshape(-1,4,7,4,7).transpose(0,1,3,2,4).reshape(-1,16,49)

class Model:
    def __init__(self,x,y):
        p=patches(x); self.pca=[PCA(4,svd_solver='full').fit(p[:,j]) for j in range(16)]
        z=self.encode(x); self.mean=z.mean(0); self.scale=z.std(0)+1e-6
        z=(z-self.mean)/self.scale
        self.cov=np.cov(z,rowvar=False)+.01*np.eye(64)
        self.clf=LogisticRegression(C=1.,max_iter=500).fit(z,y)
        self.W=self.clf.coef_; self.b=self.clf.intercept_
        self.lo=np.quantile(z,.001,axis=0); self.hi=np.quantile(z,.999,axis=0)
        self.static=np.array([np.sum((self.W@self.cov[:,4*j:4*j+4])**2) for j in range(16)])
    def encode(self,x):
        p=patches(x); return np.concatenate([self.pca[j].transform(p[:,j]) for j in range(16)],axis=1)
    def standardize(self,x): return (self.encode(x)-self.mean)/self.scale
    def quantize(self,z,bits,snr,seed):
        step=(self.hi-self.lo)/(2**bits-1)
        integers=np.rint((np.clip(z,self.lo,self.hi)-self.lo)/step).astype(np.uint16)
        shifts=np.arange(bits); source=(integers[:,:,None]>>shifts)&1
        rng=np.random.default_rng(seed)
        # Unit-energy BPSK, real AWGN variance N0/2, Eb=1.
        received=1.-2.*source+rng.normal(0,math.sqrt(1/(2*10**(snr/10))),source.shape)
        decoded=((received<0).astype(np.uint16)<<shifts).sum(axis=2)
        p=.5*math.erfc(math.sqrt(10**(snr/10)))
        return self.lo+decoded*step,step**2*(1/12+p*(4**bits-1)/3),p,float(np.mean((received<0)!=source))

class Receiver:
    def __init__(self,model,noise): self.m=model; self.noise=noise; self.cache={}
    def node(self,mask):
        if mask in self.cache: return self.cache[mask]
        if not mask: C=self.m.cov.copy()
        else:
            prev=mask&(mask-1); j=(mask^prev).bit_length()-1
            C0=self.node(prev)[0]; idx=np.arange(j*4,j*4+4)
            K=np.linalg.solve(C0[np.ix_(idx,idx)]+np.diag(self.noise[idx]),C0[idx,:]).T
            C=C0-K@C0[idx,:]; C=(C+C.T)/2
        gains=[]; reductions=[]; recon=[]
        for j in range(16):
            idx=np.arange(j*4,j*4+4)
            V=C[np.ix_(idx,idx)]+np.diag(self.noise[idx])
            K=np.linalg.solve(V,C[idx,:]).T
            A=self.m.W@C[:,idx]
            reductions.append(A@np.linalg.solve(V,A.T)); gains.append(K)
            recon.append(float(np.sum(K*C[:,idx])))
        out=(C,np.array(gains),np.array(reductions),np.array(recon))
        self.cache[mask]=out
        return out
    def run(self,z,y,policy,seed,loss=0.):
        rng=np.random.default_rng(seed); n=len(y)
        delivered=np.random.default_rng(seed+12345).random((n,12))>=loss
        predictions=np.zeros((n,13),dtype=np.int16); routes=np.zeros((n,12),dtype=np.int16)
        started=time.perf_counter()
        for i in range(n):
            mu=np.zeros(64); mask=0; attempted=set()
            # Four corner patches are local observations: never transmitted.
            for j in [0,3,12,15]:
                K=self.node(mask)[1][j]; idx=slice(4*j,4*j+4)
                mu+=K@(z[i,idx]-mu[idx]); mask|=1<<j; attempted.add(j)
            predictions[i,0]=np.argmax(self.m.W@mu+self.m.b)
            for k in range(12):
                C,K,D,recon=self.node(mask)
                if policy=='random': scores=rng.random(16)
                elif policy=='static': scores=self.m.static.copy()
                elif policy=='reconstruction': scores=recon.copy()
                elif policy=='trace': scores=np.trace(D,axis1=1,axis2=2)
                else:
                    logits=self.m.W@mu+self.m.b; top=np.argsort(logits)[-2:]; a,b=top
                    scores=D[:,a,a]+D[:,b,b]-2*D[:,a,b]
                scores[list(attempted)]=-np.inf; j=int(np.argmax(scores)); attempted.add(j); routes[i,k]=j
                if delivered[i,k]:
                    idx=slice(j*4,j*4+4); mu+=K[j]@(z[i,idx]-mu[idx]); mask|=1<<j
                predictions[i,k+1]=np.argmax(self.m.W@mu+self.m.b)
        return predictions,routes,time.perf_counter()-started

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--train',type=int,default=12000); ap.add_argument('--test',type=int,default=1000); ap.add_argument('--seeds',default='0,1,2'); ap.add_argument('--datasets',default='mnist,fashion'); args=ap.parse_args()
    out=ROOT/'results'; out.mkdir(exist_ok=True); rows=[]; meta={'args':vars(args),'python':sys.version,'platform':platform.platform(),'started':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'numpy':np.__version__}
    for dataset in args.datasets.split(','):
        x,y,xt,yt=load(dataset)
        for seed in map(int,args.seeds.split(',')):
            train_idx,_=train_test_split(np.arange(len(y)),train_size=args.train,stratify=y,random_state=seed)
            test_idx,_=train_test_split(np.arange(len(yt)),train_size=args.test,stratify=yt,random_state=seed+100)
            started=time.perf_counter(); m=Model(x[train_idx],y[train_idx]); z=m.standardize(xt[test_idx]); target=yt[test_idx]
            print(dataset,seed,'fit',round(time.perf_counter()-started,2),'full accuracy',np.mean(m.clf.predict(z)==target),flush=True)
            np.savez_compressed(out/f'{dataset}_seed{seed}_split.npz',train=train_idx,test=test_idx)
            np.savez_compressed(out/f'{dataset}_seed{seed}_model.npz',mean=m.mean,scale=m.scale,cov=m.cov,W=m.W,b=m.b,lo=m.lo,hi=m.hi,pca_mean=np.array([p.mean_ for p in m.pca]),pca_components=np.array([p.components_ for p in m.pca]))
            for bits,snr,loss,policies in [(8,8,0.,['random','static','reconstruction','trace','margin']),(4,8,0.,['static','trace','margin']),(8,4,0.,['static','trace','margin']),(8,0,0.,['static','trace','margin']),(8,8,.2,['static','trace','margin'])]:
                q,noise,ber,empirical_ber=m.quantize(z,bits,snr,seed+300)
                # Local tokens bypass the wireless channel, but retain the same quantizer.
                clean,local_noise,_,_=m.quantize(z,bits,100,seed+300)
                for j in [0,3,12,15]:
                    q[:,4*j:4*j+4]=clean[:,4*j:4*j+4]
                    noise[4*j:4*j+4]=local_noise[4*j:4*j+4]
                r=Receiver(m,noise)
                for policy in policies:
                    pred,routes,seconds=r.run(q,target,policy,seed+200,loss)
                    key=f'{dataset}_s{seed}_q{bits}_snr{snr}_loss{loss}_{policy}'
                    np.savez_compressed(out/(key+'.npz'),pred=pred,target=target,routes=routes)
                    for k in range(13):
                        # Shared schedules have implicit addresses; only margin uses value-dependent requests.
                        feedback=4 if policy=='margin' else 0
                        # One erasure acknowledgment bit is charged per attempted response, including loss-free runs.
                        rows.append(dict(dataset=dataset,seed=seed,bits=bits,snr=snr,ber=ber,empirical_ber=empirical_ber,loss=loss,policy=policy,tokens=k,total_bits=k*(4*bits+feedback+1),accuracy=float(np.mean(pred[:,k]==target)),full_accuracy=float(np.mean(m.clf.predict(z)==target)),seconds=seconds,n=len(target)))
                    print(key, 'acc@4',round(np.mean(pred[:,4]==target),4),'seconds',round(seconds,2),flush=True)
                    with (out/'metrics.csv').open('w',newline='') as f:
                        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
                del r
    meta['finished']=time.strftime('%Y-%m-%dT%H:%M:%S%z'); (out/'environment.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__': main()
