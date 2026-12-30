' 2014-02-28

Iterator Function GetPrimeFactors(n As Integer) As IEnumerable(Of Integer)
    Dim factor As Integer = 2

    Do While n <> 1 AndAlso factor * factor < n
        Do While n Mod factor = 0
            Yield factor
            n = n \ factor
        Loop
        factor += 1
    Loop
End Function
