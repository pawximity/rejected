![Rejected CLI preview](images/rejected.png)

`rejected` is meant to be a lightweight job application tracker that I built to replace the spreadsheet I was using to manage a horribly long job search. The goal is to make it easier to track applications, maintain a history of events, and eventually analyze trends across companies, industries, and resume types.

It's built with Python and SQLite and can be used directly through a CLI. It also exposes an MCP server, allowing AI agents to interact with application data and automate workflows such as reconciling job-related email correspondence against existing records.

The intent is to keep things simple, extensible, and independent of any particular AI model or agent.