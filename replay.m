% Regenerate the Supplemental Figure 3 dots that equal MATLAB default-seed rand() draws.
% Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word); the first two draws are
% then 0.8147 and 0.9058, MATLAB's well-known first values.
%
% Reads the dot heights (points CSV) and the dot -> draw pairing (draw_assignment.csv) and
% checks every paired dot against a + b*u(draw + 1).

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
u = rand(2426, 1);                     % draws 0-2425 (MATLAB index = draw + 1)
fprintf('first draws: %.4f %.4f\n', u(1), u(2));

TOL = 1.5e-5;
fid = fopen('Neural-Development-2024-PMC11452936-10.1186--s13064-024-00194-2-hydra-correlation-coefficients.csv');
fgetl(fid);
P = textscan(fid, '%s %s %s %f %f %f %f %f', 'Delimiter', ',');
fclose(fid);
pkey = strcat(P{1}, '#', cellfun(@num2str, num2cell(P{4}), 'UniformOutput', false));
cc = P{8};

fid = fopen('draw_assignment.csv');
fgetl(fid);
A = textscan(fid, '%s %f %f %f %f %s', 'Delimiter', ',');
fclose(fid);
akey = strcat(A{1}, '#', cellfun(@num2str, num2cell(A{2}), 'UniformOutput', false));

n = numel(akey); ok = 0; worst = 0;
for i = 1:n
  j = find(strcmp(pkey, akey{i}));
  g = A{4}(i) + A{5}(i) * u(A{3}(i) + 1);
  d = abs(cc(j) - g);
  worst = max(worst, d);
  ok = ok + (d < TOL);
end
fprintf('largest |published - generated|: %.2e\n', worst);
fprintf('%d of %d paired dots reproduced within %g by rng(''default''); rand (%d dots in the figure)\n', ...
        ok, n, TOL, numel(cc));
