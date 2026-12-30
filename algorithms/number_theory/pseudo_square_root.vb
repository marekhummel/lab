' 2013-04-29

Function psr(n As Long) As Long    'Pseudo Square Root, highest divisor of n lower than sqrt(n)
    Dim p As Long
    For divisor As Long = Math.Floor(Math.Sqrt(n)) To 1 Step -1
        If n Mod divisor = 0 Then
            p = divisor
            Exit For
        End If
    Next
    psr = p
End Function
