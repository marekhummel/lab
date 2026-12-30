field_width = 8
field_depths = {7, 7, 5}
field_count = 4

function checkRefuel()
	if turtle.getFuelLevel() < 10 then
		local curr = turtle.getSelectedSlot()
		turtle.select(1)
		turtle.refuel(1)
		turtle.select(curr)
	end
end

function seed()
	while turtle.getItemCount() == 0 do
		turtle.select(turtle.getSelectedSlot() + 1)
	end

	if not turtle.placeDown() then
		turtle.digDown()
		turtle.placeDown()
	end
end

function setPosition()
	turtle.forward()
	turtle.forward()
	turtle.turnLeft()
	turtle.forward()
	turtle.forward()
end

function reposition(currlvl)
	turtle.turnLeft()
	turtle.turnLeft()
	for i = 1, (field_depths[currlvl] - 1) do
		turtle.forward()
	end
	turtle.up()
end

function resetPosition()
	turtle.forward()
	for lvl = 1, #field_depths - 1 do
		for i = 1, (field_depths[lvl] - 1) do
			turtle.forward()
		end
		turtle.down()
	end
	turtle.forward()
	turtle.forward()
	turtle.forward()
	turtle.forward()
	turtle.turnRight()

	if #field_depths % 2 == 1 then
		for i = 1, (field_width + 1) * field_count - 1 do
			turtle.forward()
		end
	end

	turtle.forward()
	turtle.turnRight()
	turtle.turnRight()
end

checkRefuel()
turtle.select(2)
setPosition()

for lvl = 1, #field_depths do
	for field = 1, field_count do
		turtle.forward()
		seed()
		for x = 1, field_width do
			for z = 1, field_depths[lvl] - 1 do
				turtle.forward()
				seed()
			end

			if x ~= field_width then
				if (x + lvl) % 2 == 0 then
					turtle.turnRight()
					turtle.forward()
					turtle.turnRight()
				else
					turtle.turnLeft()
					turtle.forward()
					turtle.turnLeft()
				end

				seed()
			end

			checkRefuel()
		end

		if field ~= field_count then
			turtle.forward()
			if lvl % 2 == 0 then
				turtle.turnRight()
			else
				turtle.turnLeft()
			end
			turtle.forward()
			turtle.forward()
			if lvl % 2 == 0 then
				turtle.turnRight()
			else
				turtle.turnLeft()
			end
		end
	end

	if lvl ~= #field_depths then
		reposition(lvl)
	end
end

resetPosition()
