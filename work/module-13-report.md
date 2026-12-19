# Module 13 Completion Report

## MCP Configuration
`.mcp.json`:
```json
{
	"mcpServers": {
		"time": {
			"type": "stdio",
			"command": "docker",
			"args": [
				"run",
				"-i",
				"--rm",
				"-e",
				"LOCAL_TIMEZONE=Asia/Kolkata",
				"mcp/time"
			],
			"tools": [
				"*"
			]
		}
	}
}
```

`.vscode/mcp.json`:
```json
{ 
  "servers": { 
    "echo-windows": { 
      "command": "powershell", 
      "args": ["-ExecutionPolicy", "Bypass", "-File", "./tools/mcp-echo.ps1"] 
      
    }  
    
  }  
}
```

## Configured Servers
- time
- echo-windows
- my-mcp-server-3e76f635

## MCP Tool Test
- Tool used: echo-windows-get_time
- Output:
```
Current time: 2026-12-18 23:26:45 +05:30
```