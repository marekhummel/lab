fizzBuzz :: [String]
fizzBuzz = map fb ([1..] :: [Int]) 
  where fb x | x `mod` 3 == 0 && x `mod` 5 == 0 = "FizzBuzz"
             | x `mod` 3 == 0                   = "Fizz"
             | x `mod` 5 == 0                   = "Buzz"
             | otherwise                        = show x


play :: Int -> IO ()
play n = putStr $ unlines $ take n fizzBuzz