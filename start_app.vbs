Set WshShell = CreateObject("WScript.Shell")
Set FSO = CreateObject("Scripting.FileSystemObject")

appPath = FSO.GetParentFolderName(WScript.ScriptFullName)

' Check if app is running
Set objWMIService = GetObject("winmgmts:\\.\root\cimv2")
Set colItems = objWMIService.ExecQuery("Select * from Win32_Process Where Name Like '%python%' And CommandLine Like '%app.py%'")

If colItems.Count = 0 Then
    ' Start app minimized
    WshShell.Run "cmd /c cd /d """ & appPath & """ && pythonw app.py", 0, False
    WScript.Sleep 2000
End If

' Open browser
WshShell.Run "http://localhost:5000"

MsgBox "Todo App is running!" & vbCrLf & "Open: http://localhost:5000", vbInformation, "Todo App"