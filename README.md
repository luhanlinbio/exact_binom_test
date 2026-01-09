1. Exact Binomial Test for WGBS/EM-seq methratio file.
2. usage: python exact_binom_gz_lookup.py <input.met.txt.gz> <p0=0.01>
3. input.met.txt.gz format:
```
#chr  pos      strand  type  context  ratio  methyl_C  normal_C
chr1  3050001  +       CHG   NNCAG    0.000  0         6         
chr1  3050003  -       CHG   TACTG    0.000  0         6         
chr1  3050009  -       CHH   TTCTT    0.000  0         6         
chr1  3050013  +       CHH   AACAA    0.000  0         7        

```
