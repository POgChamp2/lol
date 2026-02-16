# GitHub Issue Creation Script for AI Agent Project
# This script creates labels and issues for the three team members

Write-Host "Setting up GitHub Issues and Labels for AI Agent Project" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host ""

# Check if GitHub CLI is installed
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Write-Host "GitHub CLI (gh) is not installed." -ForegroundColor Red
    Write-Host "Install it with: winget install GitHub.cli" -ForegroundColor Yellow
    Write-Host "Or visit: https://cli.github.com/" -ForegroundColor Yellow
    exit 1
}

# Check if authenticated
$authStatus = gh auth status 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Not authenticated with GitHub. Running 'gh auth login'..." -ForegroundColor Yellow
    gh auth login
}

Write-Host "Creating labels..." -ForegroundColor Green

# Create labels (ignore errors if they already exist)
gh label create "frontend" --color "61dafb" --description "Frontend development tasks" 2>$null
gh label create "backend" --color "68a063" --description "Backend development tasks" 2>$null
gh label create "testing" --color "f9d71c" --description "Testing and QA tasks" 2>$null
gh label create "high-priority" --color "d73a4a" --description "High priority items" 2>$null
gh label create "in-progress" --color "0e8a16" --description "Currently being worked on" 2>$null
gh label create "needs-review" --color "fbca04" --description "Ready for code review" 2>$null

Write-Host "✓ Labels created" -ForegroundColor Green
Write-Host ""

Write-Host "Creating Frontend Issues (Harshal-SL)..." -ForegroundColor Magenta

# Frontend Issues
gh issue create `
    --title "Create User Interface for Chat" `
    --body "Build a web interface for interacting with the AI agent.`n`n**Tasks:**`n- Implement real-time message display`n- Add input field for user queries`n- Create response display area`n- Add message history view`n`n**Acceptance Criteria:**`n- User can send messages and receive responses`n- UI is responsive and user-friendly`n- Messages display in real-time" `
    --label "frontend,high-priority" `
    --assignee "Harshal-SL"

gh issue create `
    --title "Implement Tool Usage Visualization" `
    --body "Display which tools the agent is using during execution.`n`n**Tasks:**`n- Show tool execution status`n- Create visual feedback for tool results`n- Display tool parameters and outputs`n- Add timeline view of tool usage`n`n**Acceptance Criteria:**`n- Users can see which tools are being executed`n- Tool results are clearly displayed`n- Visual indicators for success/failure" `
    --label "frontend" `
    --assignee "Harshal-SL"

gh issue create `
    --title "Add Configuration Panel" `
    --body "Create a settings interface for the application.`n`n**Tasks:**`n- Settings for model selection`n- API endpoint configuration`n- Theme customization options`n- Save/load user preferences`n`n**Acceptance Criteria:**`n- Users can configure all settings`n- Settings persist across sessions`n- Clean and intuitive UI" `
    --label "frontend" `
    --assignee "Harshal-SL"

Write-Host "✓ Frontend issues created" -ForegroundColor Green
Write-Host ""

Write-Host "Creating Backend Issues (its-monishhh)..." -ForegroundColor Magenta

# Backend Issues
gh issue create `
    --title "Enhance API Server" `
    --body "Improve the API server with production-ready features.`n`n**Tasks:**`n- Add authentication middleware`n- Implement rate limiting`n- Add comprehensive logging and monitoring`n- Create health check endpoints`n- Add CORS configuration`n`n**Acceptance Criteria:**`n- API is secure with authentication`n- Rate limiting prevents abuse`n- All requests are logged`n- Health endpoints return server status" `
    --label "backend,high-priority" `
    --assignee "its-monishhh"

gh issue create `
    --title "Extend Agent Capabilities" `
    --body "Add more tools and improve agent functionality.`n`n**Tasks:**`n- Add new tools to tools.py (file operations, web search, etc.)`n- Implement tool chaining logic`n- Add error handling and automatic retries`n- Create tool usage analytics`n- Optimize tool selection logic`n`n**Acceptance Criteria:**`n- At least 5 new tools added`n- Agent can chain multiple tools`n- Robust error handling in place`n- Analytics track tool usage patterns" `
    --label "backend,high-priority" `
    --assignee "its-monishhh"

gh issue create `
    --title "Database Integration" `
    --body "Set up database for persistent storage.`n`n**Tasks:**`n- Choose and setup database (SQLite/PostgreSQL)`n- Implement conversation history storage`n- Add user session management`n- Create caching layer for common responses`n- Add data export functionality`n`n**Acceptance Criteria:**`n- Conversations are persisted`n- Users can view chat history`n- Caching improves response times`n- Database is properly indexed" `
    --label "backend" `
    --assignee "its-monishhh"

Write-Host "✓ Backend issues created" -ForegroundColor Green
Write-Host ""

Write-Host "Creating Testing Issues (Kishanmc)..." -ForegroundColor Magenta

# Testing Issues
gh issue create `
    --title "Create Unit Tests" `
    --body "Implement comprehensive unit test suite.`n`n**Tasks:**`n- Test agent.py functions`n- Test API endpoints in api_server.py`n- Test individual tools in tools.py`n- Test inference_client.py`n- Achieve 80%+ code coverage`n- Set up pytest and coverage reporting`n`n**Acceptance Criteria:**`n- All core functions have unit tests`n- Code coverage is at least 80%`n- Tests are automated with CI/CD`n- Test documentation is complete" `
    --label "testing,high-priority" `
    --assignee "Kishanmc"

gh issue create `
    --title "Integration Testing" `
    --body "Create integration and load tests.`n`n**Tasks:**`n- Test end-to-end chat workflows`n- Test tool execution pipeline`n- Test API integration with inference server`n- Load testing for concurrent requests`n- Test error scenarios and edge cases`n`n**Acceptance Criteria:**`n- All workflows tested end-to-end`n- Load tests verify performance under stress`n- Edge cases are handled properly`n- Integration test suite is automated" `
    --label "testing" `
    --assignee "Kishanmc"

gh issue create `
    --title "Documentation & QA" `
    --body "Comprehensive documentation and quality assurance.`n`n**Tasks:**`n- Update README with all new features`n- Create detailed API documentation`n- Write user guide with examples`n- Create developer setup guide`n- Test setup process on clean environments (Windows/Linux/Mac)`n- Create troubleshooting guide`n`n**Acceptance Criteria:**`n- Documentation is complete and accurate`n- New users can set up in under 30 minutes`n- All features are documented`n- Common issues have solutions" `
    --label "testing" `
    --assignee "Kishanmc"

Write-Host "✓ Testing issues created" -ForegroundColor Green
Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "✓ All issues and labels created successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Visit your repository issues page to view all tasks" -ForegroundColor White
Write-Host "2. Consider creating a GitHub Project board to track progress" -ForegroundColor White
Write-Host "3. Team members should review their assigned issues" -ForegroundColor White
Write-Host ""
Write-Host "View issues: gh issue list" -ForegroundColor Cyan
Write-Host "Create project: gh project create --title 'AI Agent Development'" -ForegroundColor Cyan
