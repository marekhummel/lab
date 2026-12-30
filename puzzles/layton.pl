#!/usr/bin/env swipl

% ============================================================
% Prof. Layton Puzzles
% ============================================================

:- initialization(main, main).

main(_) :-
    (solution_eb81 -> true ; writeln('Keine Lösung gefunden.')),
    % (solution_eb56 -> true ; writeln('Keine Lösung gefunden.')),
    % (solution_cv98 -> true ; writeln('Keine Lösung gefunden.')),
    halt.

% -------------------------

% ------ Curious Village - Puzzle 098
solution_cv98 :-
	cards(Cs),
	member(clubs, Cs),
	member(spades, Cs),
	member(hearts, Cs),
	member(diamonds, Cs),
	member(joker, Cs),

	writeln('=== Lösung ==='),
	forall(
		nth1(N, Cs, Card),
		format('Card ~w: ~w~n', [N, Card])
	).

cards(Cs) :-
	length(Cs, 5),

	right(clubs, hearts, Cs),
	not_next(diamonds, spades, Cs),
	not_next(joker, spades, Cs),
	not_next(joker, clubs, Cs),
	not_next(diamonds, clubs, Cs),
	not_next(diamonds, hearts, Cs),
	not_next(spades, hearts, Cs).


% ------ Elysian Box - Puzzle 056

solution_eb56 :-
	symbols(Ss),
	member(star, Ss),
	member(x, Ss),
	member(circle, Ss),
	member(moon, Ss),
	member(diamond, Ss),

	writeln('=== Lösung ==='),
	forall(
		nth1(N, Ss, Symbol),
		format('Symbol ~w: ~w~n', [N, Symbol])
	).

symbols(Ss) :-
	length(Ss, 5),

	next(star, moon, Ss),
	nth1(2, Ss, x),
	left_of(circle, diamond, Ss),
	apart(moon, diamond, 1, Ss),
	right_of(moon, diamond, Ss).


% ------ Elysian Box - Puzzle 081
check( Solution, Guess, NValues, NPlaces ) :-
    Solution = [A,B,C,D],
    Guess    = [X,Y,Z,W],
    findall( t, (member(E, Guess), member(E, Solution)), Values ),
    length( Values, NTotal ),
	NTotal is NValues + NPlaces,
    ( A=X -> V1      is 1      ; V1      is 0  ),
    ( B=Y -> V2      is 1+V1   ; V2      is V1 ),
    ( C=Z -> V3      is 1+V2   ; V3      is V2 ),
	( D=W -> NPlaces is 1+V3   ; NPlaces is V3 ).


solution_eb81 :-
    findall( X, between(0,9,X), XS ),
    select(A,XS,RA), select(B,RA,RB), select(C,RB,RC), member(D,RC),
    check( [A,B,C,D], [4,1,5,0], 2, 2 ),
    check( [A,B,C,D], [3,0,5,4], 1, 2 ),
    check( [A,B,C,D], [0,1,2,3], 0, 2 ),
    check( [A,B,C,D], [3,5,1,4], 2, 1 ),

	writeln('=== Lösung ==='),
	format('~w ~w ~w ~w ~n', [A, B, C, D]).


% ==============================


% ---- Helper predicates for adjacency for Einstein Puzzles
left(A, B, Ls) :- append(_, [A,B|_], Ls).
right(A, B, Ls) :- left(B, A, Ls).
next(A, B, Ls) :- left(A, B, Ls); right(A, B, Ls).

not_next(A, B, Ls) :- gap(A, B, Ls).
not_next(A, B, Ls) :- gap(B, A, Ls).
gap(A, B, Ls) :- append(_, [A,_|Rest], Ls), member(B, Rest).

% Helper predicates for left/right with gaps
left_of(A, B, Ls) :- append(Prefix, [B|_], Ls), member(A, Prefix).
right_of(A, B, Ls) :- left_of(B, A, Ls).

% Predicate for distance between elements (number of elements apart)
apart(A, B, N, Ls) :- append(_, [A|Middle], Ls), append(Middle, [B|_], _), length(Middle, N).
apart(A, B, N, Ls) :- append(_, [B|Middle], Ls), append(Middle, [A|_], _), length(Middle, N).
