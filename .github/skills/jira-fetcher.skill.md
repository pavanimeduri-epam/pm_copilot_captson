# Skill Name: Jira Ticket Fetcher Skill

## Description

A reusable procedural skill used by agents to connect to EPAM Jira (`https://jiraeu.epam.com`), retrieve ticket details (summary, description, acceptance criteria), and save them as a local artifact.

## Prerequisites

- Jira MCP server is available and authenticated.

## Execution Procedure

When instructed to use this skill for a given ticket ID (for example, `EPMCDMETST-76207`), the agent must execute the following logic:

1. Verify that the root-level `artifacts/` folder exists. If it does not exist, create it.
2. Inside `artifacts/`, create a folder named with the input ticket ID. Use this value as `JIRA-ID` (for example, `artifacts/EPMCDMETST-76207/`).
3. Use the Jira MCP server's `get_issue` tool to fetch the specified issue key.
4. Extract:
   - Issue Key and Summary
   - Description and Acceptance Criteria
   - Current Status
   - Reporter
5. Save the extracted details to `artifacts/JIRA-ID/jira_story.md` in clean Markdown format.

## Error Handling

- If the Jira MCP server is unavailable or authentication fails, report the connection issue and ask the user to check the MCP server configuration.
- If the ticket is not found, notify the user and ask for the correct ticket ID.
- If the folder structure is improper, ask the user for guidance.
