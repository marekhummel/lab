#!/usr/bin/env swipl

% ============================================================
% Weihnachts Einstein Puzzle (Adventskalender 2025, Tag 17)
% ============================================================

:- initialization(main, main).

main(_) :-
    (solution -> true ; writeln('Keine Lösung gefunden.')),
    halt.

% -------------------------

solution :-
	houses(Hs),
	member(house(ApfelpunschDrinker,_,apfelpunsch,_,_), Hs),
	member(house(RentierOwner,_,_,_,rentier), Hs),

	writeln('=== Lösung ==='),
	forall(
		nth1(N, Hs, house(Nat, Color, Drink, Sweet, Pet)),
		format('Haus ~w: ~w, ~w, ~w, ~w, ~w~n', [N, Nat, Color, Drink, Sweet, Pet])
		),
	nl,
	format('Wer trinkt Apfelpunsch?  ~w~n', [ApfelpunschDrinker]),
	format('Wer hat das Rentier?     ~w~n', [RentierOwner]).

% Rules: house(Nationality, Color, Drink, Sweet, Pet)
houses(Hs) :-
	length(Hs, 5),
	member(house(_,_,_,_,rentier), Hs),                              % Rentier wird nirgends in den Regeln gelistet

    member(house(englaender,rot,_,_,_), Hs),                         % Engländer im roten Haus
	member(house(deutscher,_,_,_,hund), Hs),                         % Deutscher hat einen Hund
	member(house(brasilianer,_,zimttee,_,_), Hs),                    % Brasilianer trinkt Zimttee
    left(house(_,gruen,_,_,_), house(_,beige,_,_,_), Hs),            % Grünes Haus steht links vom beigen Haus
	member(house(_,gruen,weihnachtskaffee,_,_), Hs),                 % Weihnachtskaffee im grünen Haus
	member(house(_,_,_,zimtsterne,hamster), Hs),                     % Zimtsterne beim Hamster
    Hs = [_,_,house(_,_,milchmithonig,_,_),_,_],                     % Milch mit Honig im mittleren Haus
	member(house(_,gelb,_,dominosteine,_), Hs),                      % Dominosteine im gelben Haus
	Hs = [house(norweger,_,_,_,_)|_],                                % Norweger im ersten Haus
    next(house(_,_,_,lebkuchen,_), house(_,_,_,_,fuchs), Hs),        % Lebkuchen neben Fuchs
    next(house(_,_,_,dominosteine,_), house(_,_,_,_,pferd), Hs),     % Pferd neben Dominosteine
	member(house(_,_,chailatte,spekulatius,_), Hs),                  % Spekulatius bei Chailatte
    next(house(norweger,_,_,_,_), house(_,blau,_,_,_), Hs),          % Norweger neben blauem Haus
	member(house(kanadier,_,_,marzipankartoffeln,_), Hs),            % Kanadier isst Marzipankartoffeln
    next(house(_,_,_,lebkuchen,_), house(_,_,apfelpunsch,_,_), Hs).  % Lebkuchen neben apfelpunsch

% Helper predicates for adjacency
next(A, B, Ls) :- left(A, B, Ls).
next(A, B, Ls) :- left(B, A, Ls).
left(A, B, Ls) :- append(_, [A,B|_], Ls).
