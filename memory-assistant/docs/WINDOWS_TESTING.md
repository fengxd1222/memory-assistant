# Windows Testing Checklist

This document tracks Windows-specific testing for the Memory Assistant Plugin.

## Automated Tests

- [x] Run tests with `python -m pytest tests/ -v`
- [x] Test remember skill: "请记住：我喜欢用Windows"
- [x] Test recall skill: "请搜索：Windows"
- [x] Verify platform detection returns Windows
- [x] Verify script extension is .ps1
- [x] Verify Python command is "python"

## Manual Testing

### Installation
- [ ] Run `install.bat` as administrator
- [ ] Verify plugin copied to `%APPDATA%\claude\plugins\memory-assistant`
- [ ] Verify hooks copied to `%APPDATA%\claude\hooks\`
- [ ] Verify hooks are readable

### Hook Execution
- [ ] Test session-start.ps1 runs without errors
- [ ] Test session-end.ps1 runs without errors
- [ ] Verify environment variables are set (MEMORY_SYSTEM_HOME, MEMORY_ASSISTANT_ENABLED)

### Path Handling
- [ ] Verify paths use backslashes correctly in PowerShell
- [ ] Verify paths use forward slashes in Python (pathlib handles this)
- [ ] Test with paths containing spaces
- [ ] Test with non-ASCII characters in paths

### PowerShell
- [ ] Test with PowerShell 5.1 (Windows 10 default)
- [ ] Test with PowerShell 7+ (if available)
- [ ] Verify execution policy allows script execution

### Known Issues
- None identified yet

### Notes
- Windows testing requires actual Windows environment or VM
- GitHub Actions can be used for automated Windows testing
