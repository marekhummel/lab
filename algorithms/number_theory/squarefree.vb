' 2013-04-23

Function squarefree(n As Long) As Boolean
    Dim d As Long = 1
    Dim squareful As Boolean = False

    Do Until d > n
        d = d + 1
        If n Mod d = 0 Then
            n /= d
            If n Mod d = 0 Then
                squareful = True
                Exit Do
            End If
        End If
    Loop

    squarefree = Not squareful
End Function
