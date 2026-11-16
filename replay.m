% Regenerate the 'sd torsion' and 'sd elongation' columns of sheet [Fig. 4b] of the Source Data
% workbook of Vinci et al., "Capturing ultrafast molecular motions and lattice dynamics in spin
% crossover film using femtosecond diffraction methods", Nature Communications 16: 2043 (2025),
% https://doi.org/10.1038/s41467-025-57202-0, from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave.
%
%   rng(0);  z = randn(3361, 1);
%   sd elongation = 0.025 + 0.015 * z(3184:3222)      (1-based; 0-based positions 3183-3221)
%   sd torsion    = 0.4   + 0.15  * z(3323:3361)      (1-based; 0-based positions 3322-3360)
%
% MATLAB: rng('default') (the Mersenne Twister seeded with 5489, same as rng(0)); randn is MATLAB's own.
% Octave's randn is a different algorithm, so there the same Mersenne Twister state
% (mt19937_seed5489_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 3361;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

D = dlmread('PMC11868369-fig4b-source-data.csv', ',', 1, 0);   % time, torsion, elongation, sd torsion, sd elongation
n = 39;
gen_elong = 0.025 + 0.015 * z(3184:3184 + n - 1);
gen_tors  = 0.4   + 0.15  * z(3323:3323 + n - 1);
tol = 1e-12;
ok_e = sum(abs(D(:, 5) - gen_elong) <= tol);
ok_t = sum(abs(D(:, 4) - gen_tors) <= tol);
printf('sd elongation: %d of %d reproduced\n', ok_e, n);
printf('sd torsion: %d of %d reproduced\n', ok_t, n);
printf('\n%d of %d cells reproduced.\n', ok_e + ok_t, 2 * n);
