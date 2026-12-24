# Reproducing data in "Terminal differentiation precedes functional circuit integration in the peduncle neurons in regenerating Hydra vulgaris" with a random number generator

**Summary**

- The heights of 1,049 of the 1,405 dots in Supplemental Figure 3 (a box plot of per-pair "Correlation Coefficient" values in seven boxes) equal `a + b*u`, where `u` is a draw of MATLAB's `rand` in a fresh session (`rng('default')`, Mersenne Twister seed 5489) and `a`, `b` are round constants such as `0.32*u`, `0.1 + 0.3*u` and `0.5 + 0.25*u`. `python replay.py` reproduces all 1,049 to within 1.5e-5 correlation units (0.0033 pt on the page); the largest difference is 1.05e-5.
- The draws come from one stream, in ten runs between draw 2 and draw 2425, in order: Pre-ec5 first, then Initial-ec5, Post-ec5, and the two tdTomato(+) vs. tdTomato(+) boxes last. In five of the seven boxes the reproduced dots follow a stretch of 41-101 dots at the start of the box that are not reproduced.
- The caption and Methods present the dots as Pearson correlation coefficients between pairs of neurons, compared with a Kruskal-Wallis test. The article does not say any were simulated, and its data availability statement reads "No datasets were generated or analysed during the current study."
- The drawn boxes and whiskers equal the quartiles and 2nd/98th percentiles of all plotted dots, generated ones included, to 0.001 (`checks.py`, item 6). Of the 60 dots inside a run that are not reproduced, 29 equal the draw in their place plus a two-decimal constant (for example +0.20000) or times 10 or 100 (item 4).

## Paper

Escobar A, Kim S, Primack AS, Duret G, Juliano CE, Robinson JT. "Terminal differentiation precedes functional circuit integration in the peduncle neurons in regenerating Hydra vulgaris". *Neural Development* 2024; 19: 18.
DOI: [10.1186/s13064-024-00194-2](https://doi.org/10.1186/s13064-024-00194-2) · Europe PMC: [PMC11452936](https://europepmc.org/article/PMC/PMC11452936)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Supplemental Figure 3 is Additional file 4 of the article, `13064_2024_194_MOESM4_ESM.pdf` (Supplementary Information on the article page, [doi.org/10.1186/s13064-024-00194-2](https://doi.org/10.1186/s13064-024-00194-2), or from the PMC Open Access copy, [13064_2024_194_MOESM4_ESM.pdf](https://pmc-oa-opendata.s3.amazonaws.com/PMC11452936.1/13064_2024_194_MOESM4_ESM.pdf)). It is one vector page. The values are the heights of the coloured dots on the y axis "Correlation Coefficient", in seven boxes (Pre-ec5, Initial-ec5 and Post-ec5; blue, purple and red pair types). `Neural-Development-2024-PMC11452936-10.1186--s13064-024-00194-2-hydra-correlation-coefficients.csv` in this repository lists every dot with its position in points and its height in correlation units, read from that PDF by `extract_figure_points.py`; `dot` numbers the dots of each box in the order the PDF draws them.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Neural-Development-2024-PMC11452936-10.1186--s13064-024-00194-2-hydra-correlation-coefficients.git
   cd Neural-Development-2024-PMC11452936-10.1186--s13064-024-00194-2-hydra-correlation-coefficients
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState(5489)`, whose `random_sample()` doubles are bit-identical to MATLAB's `rand` after `rng('default')` and have not changed between NumPy versions. `replay.m` runs the same check in GNU Octave (or MATLAB).
4. **Run the replay.**
   ```
   python replay.py
   ```
   prints
   ```
Supplemental Figure 3, dots equal to a + b*u, u = MATLAB rand after rng('default') (seed 5489)
  Pre-ec5 | tdTomato(-) vs. tdTomato(-)          189 of  307 dots
  Initial-ec5 | tdTomato(-) vs. tdTomato(-)      100 of  149 dots
  Initial-ec5 | tdTomato(-) vs. tdTomato(+)      112 of  177 dots
  Initial-ec5 | tdTomato(+) vs. tdTomato(+)       45 of   50 dots
  Post-ec5 | tdTomato(-) vs. tdTomato(-)         189 of  233 dots
  Post-ec5 | tdTomato(-) vs. tdTomato(+)         311 of  361 dots
  Post-ec5 | tdTomato(+) vs. tdTomato(+)         103 of  128 dots
  draws plotted twice: [177, 178, 179, 180, 181]
  largest |published - generated|: 1.05e-05 (tolerance 1.5e-05)
1049 of 1049 paired dots reproduced within 1.5e-05 by MATLAB rng('default'); rand (1049 of 1405 dots in the figure)
   ```
   Success is the last line `1049 of 1049 ...` and exit status 0. It writes `compare.csv`: published height, generated value and difference for every reproduced dot.
5. **Check it by hand, without this repository's code.** Paste into Python:
   ```python
   import numpy as np
   u = np.random.RandomState(5489).random_sample(2426)   # MATLAB: rng('default'); u = rand(2426, 1)
   print(np.round(0.32 * u[2:7], 4))                     # draws 2-6
   print(np.round(0.1 + 0.3 * u[2198:2201], 4))          # draws 2198-2200
   print(np.round(0.5 + 0.25 * u[2298:2301], 4))         # draws 2298-2300
   ```
   It prints
   ```
   [0.0406 0.2923 0.2024 0.0312 0.0891]
   [0.2954 0.3594 0.1168]
   [0.5595 0.5609 0.5262]
   ```
   These equal, to 4 decimals, the heights of Pre-ec5 dots 101-105 (0.0406, 0.2923, 0.2024, 0.0312, 0.0891), Initial-ec5 tdTomato(+) vs. tdTomato(+) dots 0-2 (0.2954, 0.3594, 0.1168) and Post-ec5 tdTomato(+) vs. tdTomato(+) dots 0-2 (0.5595, 0.5609, 0.5262) in the points CSV. You can read them off the PDF yourself: height = (294.738 − y) / 218.78 with y in points from the top of the page.
6. **The other language.** `octave --no-gui --quiet replay.m` ends with `1049 of 1049 paired dots reproduced within 1.5e-05 by rng('default'); rand (1405 dots in the figure)`.

## Dataset

The study images calcium activity of neurons in the regenerating foot of *Hydra* (n = 5 animals) and asks when tdTomato-positive ec5 neurons join synchronised activity.

- Supplemental Figure 3 caption: "Correlation coefficient comparison between time points and between cell groups. Note that in the pre-ec5 time point, there are only tdTomato-negative neurons. Top line of the box corresponds to the third quantile (75%), middle line of the box corresponds to the median (50%), and the bottom line of the box corresponds to the first quantile (25%). The higher end of the whisker corresponds to 98%, and the lower end of the whisker corresponds to 2%. Kruskal-Wallis test with post hoc Dunn-Sidak test was used to evaluate statistical significance."
- Methods, "Statistical analysis of neural activity": "To evaluate the level of synchrony in the neurons of interest, all obtained traces were compared to each other by measuring the linear dependence between two arbitrary cells’ activity and assigning a Pearson correlation coefficient (calculated with the MATLAB function corrcoef)." and "To compare the difference of correlation coefficients within and between the regeneration time points (Fig. 3 e), we performed a Kruskal-Wallis test with post hoc Dunn-Sidak test."
- Fig. 3e in the article shows the same three time periods as a raster image, with tdTomato(-) vs. tdTomato(-) and tdTomato(-) vs. tdTomato(+) pairs both in blue; its caption reads "Dots represent correlation levels between two arbitrary neurons’ activity."
- "Availability of data and materials": "No datasets were generated or analysed during the current study." The words simulated, synthetic or illustrative do not occur in the article; the only "random" is "we randomly selected 5 neurons from one regenerating Hydra" (Results), about Fig. 3a-d.

## Finding

In a fresh MATLAB session these lines produce every reproduced dot, box by box, in the order the figure draws them:

```matlab
rng('default')                  % a fresh MATLAB session: Mersenne Twister, seed 5489
u = rand(2426, 1);              % draws 0-2425; u(k + 1) is draw k

% Ten runs of consecutive draws, each scaled to a correlation coefficient a + b*u.
r1  = 0.32 * u(3:202);          % draws 2-201
r2  = 0.25 * u(1153:1231);      % draws 1152-1230
r3  = 0.1 + 0.3 * u(1366:1498); % draws 1365-1497
r4  = 0.7 + 0.15 * u(1499:1598);% draws 1498-1597
r5  = 0.6 + 0.09 * u(1701:1898);% draws 1700-1897
r6  = 0.4 + 0.15 * u(1899:1998);% draws 1898-1997
r7  = 0.54 + 0.06 * u(1999:2098);% draws 1998-2097
r8  = 0.4 + 0.16 * u(2099:2198);% draws 2098-2197
r9  = 0.1 + 0.3 * u(2199:2248); % draws 2198-2247
r10 = 0.5 + 0.25 * u(2299:2426);% draws 2298-2425

% Which box shows each draw, one character per draw (read from the figure):
% n = tdTomato(-) vs. tdTomato(-), p = tdTomato(-) vs. tdTomato(+),
% x = tdTomato(+) vs. tdTomato(+), '-' = no dot of the box is paired with this draw in drawing order.
b1  = 'nnnnnnnnnnnnnnnnnnnnnnnnnnnnnn-nnnnnnnnnnnnnnnnnnnnnnnnnn-nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn-nnnnnnnnnnnnnnnnnnnnnnnn-nnnnnn--nnnnnnnnnn-nnn-nnnn-n--nn-nnnnnnnnnnn--nn-nnnnnnnnnn-n';
b2  = 'pppppnpnnnpnnnnpnnnpnnnpnnnpppppppppppppppppppppnnnnpnpppppnnnnpnpnnpnnnnnnnppp';
b3  = 'pppppppppnnnppnppppppnnnnpnpnnpnnnnnpnnnnpnnnnpnpnpnpnnpnnpnpnnnnnnppppnpnnpnnnpnnppppnpppppppnnppnnnppppnnppnppppppppppnnnpnnnnpnpnp';
b4  = 'ppnpppppnppppn-ppp-pnppppnpppnpp-nppnnn-npnppppn-ppppnnnppppn-ppn-pppppn-pnpp-pnnnnnn-nnnnnn-pnnpppn';
b5  = 'pppnnn-nnppnppnnnn-nnnnnnnp-nppppp-ppnnn-nppppppnpp-pnpnnnn-nnnnnnnn-nnnp-nnnnnnppppppp-nnnpppp-ppppppppppnppppp-pppnpppp-pppppnnn-nnnnnnnpp-ppppppn-pppppppnp-pppppppppppppnnnnnnnnnp-pppppnppnpp-ppp';
b6  = 'ppnpppn-ppn-p-pnnnnppppnpp-p-ppn-ppp-p-n-p-pppnppp-pnppppnp-p-pnppppp-ppppn-p---p-pp-pppnp-ppppppnp-';
b7  = 'ppnpp-pp-nppppppnppp-pp-nnnpppn-ppppppnp-pppnppp-p-nnnn-n--nnppp-ppnnnn-n-npppppp-ppppnpp-p-pp-npppp';
b8  = 'pn-p-p-pn-nnnnnnn--ppnpnpppnpp--ppp-nn-nn--nnnn--nnnnnnnppp-pp-pppn-nn-nnnnn--n-npp-p-pppnp-p---p-nn';
b9  = 'xxx-xxxxxxxxxxxxxxxxxxxx-xxxxxxx-xxxxx-xxxx-xxxxxx';
b10 = 'xxx-xxxxxxxx-xx--xx-xxxxxxxxxxxx-xxxxxxx-xxxxx-xxxxxxxxxx-x-xxxxxxxxxxxxxxxx-xxxx-x--x-xxxxx-xxxxxxx-xx-xxxxxxxxx---x-xxxx-x-xx-';

% The boxes, in the order the figure draws their dots
pre_nn  = [r1(b1 == 'n'); r1(176:180)];      % Pre-ec5 dots 101-305 (draws 177-181 shown twice)
init_nn = [r2(b2 == 'n'); r3(b3 == 'n')];    % Initial-ec5, tdTomato(-) vs. tdTomato(-), dots 48-147
init_np = [r2(b2 == 'p'); r3(b3 == 'p')];    % Initial-ec5, tdTomato(-) vs. tdTomato(+), dots 53-175
init_pp = r9(b9 == 'x');                     % Initial-ec5, tdTomato(+) vs. tdTomato(+), dots 0-49
post_nn = [r4(b4 == 'n'); r5(b5 == 'n'); r6(b6 == 'n'); r7(b7 == 'n'); r8(b8 == 'n')];  % dots 41-232
post_np = [r4(b4 == 'p'); r5(b5 == 'p'); r6(b6 == 'p'); r7(b7 == 'p'); r8(b8 == 'p')];  % dots 48-360
post_pp = r10(b10 == 'x');                   % Post-ec5, tdTomato(+) vs. tdTomato(+), dots 0-126
```

- **Distributions.** Every run is uniform on a round interval: [0, 0.32] (Pre-ec5), [0, 0.25] and [0.1, 0.4] (Initial-ec5, tdTomato(-) boxes), [0.1, 0.4] (Initial-ec5, tdTomato(+) vs. tdTomato(+)), [0.7, 0.85], [0.6, 0.69], [0.4, 0.55], [0.54, 0.60] and [0.4, 0.56] (Post-ec5, tdTomato(-) boxes) and [0.5, 0.75] (Post-ec5, tdTomato(+) vs. tdTomato(+)).
- **Stream positions.** One stream, seeded once: draws 2-201, 1152-1230, 1365-1497, 1498-1597, 1700-1897, 1898-1997, 1998-2097, 2098-2197, 2198-2247 and 2298-2425 (0-based). Draws 0-1, 202-1151, 1231-1364, 1598-1699 and 2248-2297 are paired with no dot (`checks.py`, item 2).
- **The split between boxes.** In the Initial-ec5 and Post-ec5 runs, consecutive draws go to the tdTomato(-) vs. tdTomato(-) or the tdTomato(-) vs. tdTomato(+) box, keeping their order within each box. In the two Initial-ec5 runs every one of the 212 draws is a dot of one of the two boxes. The split is read from the figure (the strings `b2`-`b8`, written by `match_draws.py`); no rule that produces it was found.
- **Repeated dots.** Pre-ec5 dots 301-305 repeat dots 276-280 (draws 177-181).
- **Not reproduced.** 356 dots: the first 41-101 dots of five boxes (291 dots, item 5), 60 dots inside the runs (item 4), one dot between two runs (Post-ec5 tdTomato(-) vs. tdTomato(+) dot 102) and the last dot of four boxes. They are grey in the overlay.
- The values are unrounded doubles. The paper does not say any of them were simulated.

**Tolerance.** A dot position has no printed digits. `extract_figure_points.py` converts each dot's centre to correlation units with a straight line through the six y-axis ticks (largest tick residual 7.3e-6, item 1). `replay.py` accepts a dot within 1.5e-5 (about 0.0033 pt, under 0.1% of the 4.88 pt dot); the largest difference is 1.05e-5. With 19 other seeds (5480-5499) the same runs, constants and tolerance pair 18-33 dots instead of 1,044 (item 3).

## Published vs generated values

First, second and last reproduced dot of each box (`compare.csv` has all 1,049). `published` is the dot height read off the y axis; `generated` is `a + b*u`.

<table>
<tr><th rowspan="2">box (time period, pair type)</th><th rowspan="2">dot</th><th rowspan="2">draw</th><th rowspan="2">recipe</th><th colspan="3">Correlation coefficient</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th></tr>
<tr><td>Pre-ec5, tdTomato(-) vs. tdTomato(-)</td><td>101</td><td>2</td><td>0 + 0.32*u</td><td>0.04064</td><td>0.04064</td><td>7.94e-06</td></tr>
<tr><td>Pre-ec5, tdTomato(-) vs. tdTomato(-)</td><td>102</td><td>3</td><td>0 + 0.32*u</td><td>0.29229</td><td>0.29228</td><td>6.99e-06</td></tr>
<tr><td>Pre-ec5, tdTomato(-) vs. tdTomato(-)</td><td>300</td><td>201</td><td>0 + 0.32*u</td><td>0.12116</td><td>0.12116</td><td>3.52e-06</td></tr>
<tr><td>Initial-ec5, tdTomato(-) vs. tdTomato(-)</td><td>48</td><td>1157</td><td>0 + 0.25*u</td><td>0.20829</td><td>0.20829</td><td>3.84e-06</td></tr>
<tr><td>Initial-ec5, tdTomato(-) vs. tdTomato(-)</td><td>49</td><td>1159</td><td>0 + 0.25*u</td><td>0.18746</td><td>0.18746</td><td>7.09e-06</td></tr>
<tr><td>Initial-ec5, tdTomato(-) vs. tdTomato(-)</td><td>147</td><td>1496</td><td>0.1 + 0.3*u</td><td>0.35001</td><td>0.35001</td><td>6.13e-07</td></tr>
<tr><td>Initial-ec5, tdTomato(-) vs. tdTomato(+)</td><td>53</td><td>1152</td><td>0 + 0.25*u</td><td>0.08583</td><td>0.08582</td><td>4.15e-06</td></tr>
<tr><td>Initial-ec5, tdTomato(-) vs. tdTomato(+)</td><td>55</td><td>1153</td><td>0 + 0.25*u</td><td>0.23401</td><td>0.23401</td><td>2.64e-06</td></tr>
<tr><td>Initial-ec5, tdTomato(-) vs. tdTomato(+)</td><td>175</td><td>1497</td><td>0.1 + 0.3*u</td><td>0.22109</td><td>0.22109</td><td>1.52e-06</td></tr>
<tr><td>Initial-ec5, tdTomato(+) vs. tdTomato(+)</td><td>0</td><td>2198</td><td>0.1 + 0.3*u</td><td>0.29537</td><td>0.29538</td><td>-5.90e-06</td></tr>
<tr><td>Initial-ec5, tdTomato(+) vs. tdTomato(+)</td><td>1</td><td>2199</td><td>0.1 + 0.3*u</td><td>0.35938</td><td>0.35939</td><td>-2.15e-06</td></tr>
<tr><td>Initial-ec5, tdTomato(+) vs. tdTomato(+)</td><td>49</td><td>2247</td><td>0.1 + 0.3*u</td><td>0.13956</td><td>0.13955</td><td>6.86e-06</td></tr>
<tr><td>Post-ec5, tdTomato(-) vs. tdTomato(-)</td><td>41</td><td>1500</td><td>0.7 + 0.15*u</td><td>0.72103</td><td>0.72104</td><td>-6.97e-06</td></tr>
<tr><td>Post-ec5, tdTomato(-) vs. tdTomato(-)</td><td>42</td><td>1506</td><td>0.7 + 0.15*u</td><td>0.76372</td><td>0.76373</td><td>-6.10e-06</td></tr>
<tr><td>Post-ec5, tdTomato(-) vs. tdTomato(-)</td><td>232</td><td>2197</td><td>0.4 + 0.16*u</td><td>0.50195</td><td>0.50194</td><td>3.76e-06</td></tr>
<tr><td>Post-ec5, tdTomato(-) vs. tdTomato(+)</td><td>48</td><td>1498</td><td>0.7 + 0.15*u</td><td>0.75853</td><td>0.75853</td><td>-7.64e-07</td></tr>
<tr><td>Post-ec5, tdTomato(-) vs. tdTomato(+)</td><td>49</td><td>1499</td><td>0.7 + 0.15*u</td><td>0.75406</td><td>0.75407</td><td>-2.81e-06</td></tr>
<tr><td>Post-ec5, tdTomato(-) vs. tdTomato(+)</td><td>360</td><td>2194</td><td>0.4 + 0.16*u</td><td>0.54821</td><td>0.54821</td><td>1.96e-06</td></tr>
<tr><td>Post-ec5, tdTomato(+) vs. tdTomato(+)</td><td>0</td><td>2298</td><td>0.5 + 0.25*u</td><td>0.55947</td><td>0.55947</td><td>-2.03e-07</td></tr>
<tr><td>Post-ec5, tdTomato(+) vs. tdTomato(+)</td><td>1</td><td>2299</td><td>0.5 + 0.25*u</td><td>0.56091</td><td>0.56091</td><td>-6.34e-07</td></tr>
<tr><td>Post-ec5, tdTomato(+) vs. tdTomato(+)</td><td>126</td><td>2424</td><td>0.5 + 0.25*u</td><td>0.68345</td><td>0.68344</td><td>6.92e-06</td></tr>
</table>

## Figure overlays

Red ring: a published dot that the generator reproduces. Black `+`: the generated value, at the dot's own x position. Grey ring: a dot that is not reproduced (`python make_overlays.py`).

![Figure S3: 1049 of 1405 points reproduced](overlays/figure_S3_overlay.png)
Supplemental Figure 3 of Escobar et al. 2024 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Reading the PDF.** 1,405 dots in 7 boxes (307, 149, 177, 50, 233, 361, 128). Six y-axis ticks, 43.753-43.758 pt apart; largest residual of the straight-line calibration 7.3e-6.
2. **Draws accounted for.** Of the 1,188 draws in the ten runs, 1,044 are paired with a dot. All 79 and 133 draws of the two Initial-ec5 runs do; 5-28 draws of each other run do not.
3. **Controls.** The same matching (same runs, constants and tolerance) with seeds 5480-5488 and 5490-5499 pairs 18-33 dots (mean 24.8), against 1,044 with seed 5489.
4. **Dots inside a run that are not reproduced.** 60 dots. 29 of them equal the unused draw at their place plus a two-decimal constant (23: +0.02, +0.04, +0.07, +0.10, +0.12, +0.13, +0.16, +0.18, +0.20, +0.25, +0.30, +0.40) or times 10 or 100 (6, all in Pre-ec5). For example Initial-ec5 tdTomato(+) vs. tdTomato(+) dots 3, 24, 32, 38 and 43, the five highest of that box, are draws 2201, 2222, 2230, 2236 and 2241 plus 0.20, 0.30, 0.25, 0.12 and 0.40. 11 tdTomato(-) vs. tdTomato(+) dots of Initial-ec5 (including the highest dot of the figure, 0.888) sit between dots whose draws are consecutive. One Post-ec5 dot (tdTomato(-) vs. tdTomato(+) dot 225) is 6e-5 from the draw at its place.
5. **Start of each box, and repeats.** Dots 0-100 (Pre-ec5), 0-47 and 0-52 (Initial-ec5, blue and purple), 0-40 and 0-47 (Post-ec5, blue and purple) are not reproduced. Within these stretches, runs of 2-4 dots recur later in the same box at identical heights (to 0.0001 pt), for example Initial-ec5 blue dots 0-3 as dots 12-15 and Pre-ec5 dots 11-13 as dots 71-73; 143 of the 1,405 dots share their exact height with another dot.
6. **Boxes and whiskers.** For all seven boxes the drawn first quartile, median, third quartile and whisker ends equal MATLAB-style percentiles (25, 50, 75, 2 and 98) of all plotted dots of the box, to 0.001: the box plots were computed from the plotted dots, generated ones included.
7. **Significance marks.** Kruskal-Wallis over the seven boxes of plotted dots: H = 999.9, p = 9.2e-213. Dunn tests for the two pairs marked "n.s.": p = 0.357 (Initial-ec5) and 0.771 (Post-ec5) before, 1.000 after Sidak adjustment for 21 comparisons. Both agree with the marks.
8. The label strings in the Finding program equal those derived from `draw_assignment.csv` (10 of 10).

`screen/` holds an independent `rngdetect screen` (CPU, default matchers, all indexed generators and seeds, MATLAB's own included) of the 356 unreproduced dots, one column per box (`screen/make_inputs.py`). It found no hit.

## Not explained

- **The first 41-101 dots of five boxes** and the other unreproduced dots (356 in all). No generator in the screen's index reproduces them. They contain repeated runs of identical heights (item 5). They may be measured values, edited values or output of something not indexed.
- **How the draws were split** between the two tdTomato(-) boxes of each time period (`b2`-`b8`). No threshold on neighbouring draws produces it.
- **Unused draws:** 0-1, 202-1151, 1231-1364, 1598-1699 and 2248-2297, and the 144 draws inside the runs that are paired with no dot.
- **Dots that differ from their draw by a constant** (item 4). The figure alone does not show how they were changed. The other 31 of the 60 dots inside runs either have no unused draw in their place (11 Initial-ec5 dots) or differ from it by amounts that are not round.
- **Fig. 3e** of the article plots the same comparison as a raster image; it was not compared dot for dot.

## Open checks

- The authors' MATLAB scripts or per-pair correlation values would show which dots are measurements. None are published ("No datasets were generated or analysed during the current study").
- Whether Fig. 3e (raster) shows the same dots as Supplemental Figure 3: its boxes look alike, but this was not measured.
- No earlier version (preprint or thesis) was looked up in this repository.

## Technical notes

- MATLAB's `rand` in a fresh session and NumPy's `RandomState(5489).random_sample()` produce the same doubles (53-bit, two 32-bit words each). Octave loads the same state from `mt19937_seed5489_state.txt`.
- `match_draws.py` pairs dots and draws by a monotone matching per run and box (dot order and draw order both increasing). The constants and run limits are fixed in the script; only the pairing is computed.
- The screen's replay kit ("Generator details" below) compares PDF coordinates in points with a float32-sized tolerance, which a dot position cannot meet, so it reports 2 of 232 values reproduced and 230 more within its own fit tolerance. Its 13 blocks are parts of the runs starting at draws 2, 1152, 2198 and 2298 here; this repository converts the dots to correlation units and uses the explicit tolerance above.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-file screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `294.7369838484211 + -70.00939646500986 * np.random.random_sample(114)` | `rng('default')`, then `294.7369838484211 + -70.00939646500986 * rand(114, 1)` | 60–113 | 1 of 53 |
| F1B2 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `294.737332510296 + -70.00962127140043 * np.random.random_sample(32)` | `rng('default')`, then `294.737332510296 + -70.00962127140043 * rand(32, 1)` | 2–31 | 0 of 28 |
| F1B3 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `294.73750779232194 + -70.0098954779305 * np.random.random_sample(59)` | `rng('default')`, then `294.73750779232194 + -70.0098954779305 * rand(59, 1)` | 33–58 | 0 of 26 |
| F1B4 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `294.7364309750144 + -70.00874021069183 * np.random.random_sample(139)` | `rng('default')`, then `294.7364309750144 + -70.00874021069183 * rand(139, 1)` | 115–138 | 0 of 22 |
| F1B5 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `272.858998998826 + -65.63370904479773 * np.random.random_sample(2222)` | `rng('default')`, then `272.858998998826 + -65.63370904479773 * rand(2222, 1)` | 2202–2221 | 1 of 19 |
| F1B6 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `185.34775897521038 + -54.695321298921066 * np.random.random_sample(2374)` | `rng('default')`, then `185.34775897521038 + -54.695321298921066 * rand(2374, 1)` | 2358–2373 | 0 of 14 |
| F1B7 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `294.73627570045477 + -54.693035717502376 * np.random.random_sample(1192)` | `rng('default')`, then `294.73627570045477 + -54.693035717502376 * rand(1192, 1)` | 1179–1191 | 0 of 12 |
| F1B8 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `185.34792128137315 + -54.69536002283458 * np.random.random_sample(2330)` | `rng('default')`, then `185.34792128137315 + -54.69536002283458 * rand(2330, 1)` | 2318–2329 | 0 of 11 |
| F1B9 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `294.73777689722 + -70.01104835246397 * np.random.random_sample(185)` | `rng('default')`, then `294.73777689722 + -70.01104835246397 * rand(185, 1)` | 174–184 | 0 of 9 |
| F1B10 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `185.34778257805246 + -54.69490013710236 * np.random.random_sample(2411)` | `rng('default')`, then `185.34778257805246 + -54.69490013710236 * rand(2411, 1)` | 2399–2410 | 0 of 10 |
| F1B11 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `294.73812827741585 + -70.01133933137879 * np.random.random_sample(158)` | `rng('default')`, then `294.73812827741585 + -70.01133933137879 * rand(158, 1)` | 148–157 | 0 of 9 |
| F1B12 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `294.7390770861127 + -70.01260368913256 * np.random.random_sample(200)` | `rng('default')`, then `294.7390770861127 + -70.01260368913256 * rand(200, 1)` | 190–199 | 0 of 10 |
| F1B13 | 13064_2024_194_MOESM4_ESM.pdf [page 1], y | `np.random.seed(5489)`, then `185.3470470385524 + -54.694079352418086 * np.random.random_sample(2355)` | `rng('default')`, then `185.3470470385524 + -54.694079352418086 * rand(2355, 1)` | 2345–2354 | 0 of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `extract_figure_points.py` | reads the dots and y-axis ticks from the supplementary PDF |
| `Neural-Development-...-hydra-correlation-coefficients.csv` | every dot: box, drawing order, position (pt), height (correlation units) |
| `axes.csv` | the y-axis ticks and calibration residuals |
| `match_draws.py` | the ten runs and constants; pairs dots with draws |
| `draw_assignment.csv` | dot -> draw pairs written by `match_draws.py` |
| `replay.py` | regenerates the paired dots with NumPy, writes `compare.csv`, exits non-zero on a mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same check in MATLAB / GNU Octave |
| `compare.csv` | published, generated and difference for every reproduced dot |
| `checks.py` | observations 1-8 |
| `make_overlays.py`, `overlays/figure_S3_overlay.png` | the figure with reproduced dots marked |
| `screen/` | input and output of the independent screen of the unreproduced dots |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python extract_figure_points.py   # needs sources/13064_2024_194_MOESM4_ESM.pdf
python match_draws.py
python replay.py
python checks.py                  # needs the same PDF
python make_overlays.py           # needs the same PDF
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This study was partially supported by the National Science Foundation EDGE (IOS-1829158), the W.M. Keck Foundation, National Institute on Aging of the National Institutes of Health R21 AG067034, and National Institutes of Health R35 GM133689."
