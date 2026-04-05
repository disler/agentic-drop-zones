# Working Directory Enforcement

**CRITICAL REQUIREMENT**: You MUST execute all commands and operations in the specified working directory.

## Working Directory: [[WORKING_DIR]]

**MANDATORY ACTIONS**:
1. **Change to working directory IMMEDIATELY**: Use `cd "[[WORKING_DIR]]"` as your first action
2. **Verify location**: Confirm you are in the correct directory with `pwd`
3. **All operations**: Execute ALL file operations, git commands, and tool usage from this directory
4. **Path resolution**: Use relative paths from this working directory for all operations

## Enforcement Rules

### ✅ REQUIRED BEHAVIOR:
- Start every session by changing to the working directory
- Use relative paths from the working directory
- Execute git operations from the working directory
- Create/modify files relative to the working directory
- Run all commands from the working directory context

### ❌ FORBIDDEN BEHAVIOR:
- Working from any other directory
- Using absolute paths that bypass the working directory
- Executing commands from the drop zone directory
- Ignoring the working directory specification

## Example Command Sequence:
```bash
# ALWAYS start with this
cd "[[WORKING_DIR]]"
pwd  # Verify location

# Then proceed with your work
git status
# ... other operations
```

**FAILURE TO COMPLY**: If you do not work from the specified directory, your output will be invalid and the task will fail.