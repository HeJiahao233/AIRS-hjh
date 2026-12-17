import unittest
import run_experiments as e
np=e.np
class ProtocolTests(unittest.TestCase):
    def test_posterior_matches_batch(self):
        rng=np.random.default_rng(0)
        class M: pass
        m=M(); a=rng.normal(size=(64,64));m.cov=a@a.T+.1*np.eye(64);m.W=rng.normal(size=(10,64))
        noise=np.full(64,.03);r=e.Receiver(m,noise);mask=(1<<1)|(1<<5)|(1<<11)
        idx=np.concatenate([np.arange(j*4,j*4+4) for j in [1,5,11]])
        exact=m.cov-m.cov[:,idx]@np.linalg.solve(m.cov[np.ix_(idx,idx)]+np.diag(noise[idx]),m.cov[idx,:])
        np.testing.assert_allclose(r.node(mask)[0],exact,atol=1e-10)
    def test_all_tokens_policy_invariance_and_budget(self):
        import csv
        with (e.ROOT/'results/metrics.csv').open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),1326)
        for row in rows:
            self.assertEqual(int(row['total_bits']),int(row['tokens'])*(4*int(row['bits'])+1+(4 if row['policy']=='margin' else 0)))
        for d in ['mnist','fashion']:
            for s in range(3):
                pred=[]
                for p in ['random','static','reconstruction','trace','margin']:
                    z=np.load(e.ROOT/'results'/f'{d}_s{s}_q8_snr8_loss0.0_{p}.npz');pred.append(z['pred'][:,-1])
                    for route in z['routes']: self.assertEqual(len(set(route)),12)
                for a in pred[1:]: np.testing.assert_array_equal(pred[0],a)
    def test_awgn_ber(self):
        import csv,math
        with (e.ROOT/'results/metrics.csv').open() as f: rows=list(csv.DictReader(f))
        for row in rows:
            p=float(row['ber']); empirical=float(row['empirical_ber']); n=int(row['n'])*64*int(row['bits'])
            self.assertLess(abs(empirical-p),6*math.sqrt(p*(1-p)/n)+1/n)
if __name__=='__main__':unittest.main()
