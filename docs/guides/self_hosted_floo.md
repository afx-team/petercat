## Deploying PeterCat on Floo: Preparation Steps

Before deploying PeterCat on [Floo](https://getfloo.com), ensure you have completed the following prerequisites:

- Set up a Floo account and create a Floo API key. Your agent or terminal will use it as the `FLOO_KEY` environment variable.
- Clone the PeterCat repository locally.
- Have the same third-party accounts the AWS deployment needs: a GitHub App, Auth0, and an LLM provider (OpenAI, Gemini, Tavily, and Whisker RAG).

Floo runs production web apps with managed Postgres, sign-in, scheduled jobs, file storage, secrets, and logs, all managed through its MCP server (`https://api.getfloo.com/mcp`) and API. PeterCat deploys to Floo as two services (the FastAPI server in `server/` and the Next.js client in `client/`) backed by one Floo Postgres database, instead of the Lambda + Supabase stack used in the AWS guide.

### Step 1: Connect Your Agent to the Floo MCP Server

Add Floo's remote MCP server to your agent's MCP configuration:

```json
{
  "mcpServers": {
    "floo": {
      "url": "https://api.getfloo.com/mcp",
      "headers": {
        "Authorization": "Bearer ${FLOO_KEY}"
      }
    }
  }
}
```

See the [Floo MCP guide](https://getfloo.com/docs/guides/mcp) for setup details. The steps below are written as the operations you ask your agent to perform with the Floo tools; the same operations are available from the Floo dashboard.

### Step 2: Create the Floo Postgres Database

Create a Postgres database in your Floo project and note its connection string. PeterCat's schema lives in the `migrations/` folder (`migrations/supabase` and `migrations/roles.sql`). Apply it to the Floo database with the Supabase CLI, the same way the local guide does:

```bash
cd migrations
supabase db push --db-url "<your Floo Postgres connection string>"
```

### Step 3: Deploy the Server

Create a Floo service from the `server/` directory. The server is a FastAPI app started with uvicorn:

```bash
cd server
uvicorn main:app --host 0.0.0.0 --port 8001
```

Set the server's environment variables (Floo secrets) to the same values the AWS guide passes as parameter overrides, pointing the Supabase settings at your Floo Postgres database:

```bash
API_URL=<the public URL of your Floo server service>
WEB_URL=<the public URL of your Floo client service>
SUPABASE_URL=<your Floo Postgres endpoint>
SUPABASE_SERVICE_KEY=<your Floo Postgres service key>
OPENAI_API_KEY=$OPENAI_API_KEY
GEMINI_API_KEY=$GEMINI_API_KEY
TAVILY_API_KEY=$TAVILY_API_KEY
X_GITHUB_APP_ID=$X_GITHUB_APP_ID
X_GITHUB_APPS_CLIENT_ID=$X_GITHUB_APPS_CLIENT_ID
X_GITHUB_APPS_CLIENT_SECRET=$X_GITHUB_APPS_CLIENT_SECRET
FASTAPI_SECRET_KEY=$FASTAPI_SECRET_KEY
AUTH0_DOMAIN=$AUTH0_DOMAIN
AUTH0_CLIENT_ID=$AUTH0_CLIENT_ID
AUTH0_CLIENT_SECRET=$AUTH0_CLIENT_SECRET
API_IDENTIFIER=$API_IDENTIFIER
```

Note: PeterCat talks to its database through the Supabase client settings (`SUPABASE_URL` / `SUPABASE_SERVICE_KEY`). If your Floo Postgres endpoint does not expose a Supabase-compatible API surface, keep those two variables pointed at a Supabase project and use Floo for the client and server hosting only.

### Step 4: Deploy the Client

Create a second Floo service from the `client/` directory. The client is a Next.js app; `docker/Dockerfile.vercel` shows the standalone build the repo already uses for hosted deployments. Set its environment before building:

```bash
NEXT_PUBLIC_API_DOMAIN=<the public URL of your Floo server service>
```

### Step 5: Check Your Service

Once both services are deployed, Floo shows each service's public URL and logs in the dashboard (and through the MCP tools). Test the server the same way the AWS guide does:

```bash
curl <your Floo server service URL>/api/health_checker
```

Then open the client service URL in your browser and confirm PeterCat loads and can create a bot.
