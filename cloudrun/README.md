# Cloud Run deployment candidate

The existing .NET 8 API, FastAPI ML service and static dashboard run in one container behind NGINX. Original MIT source and local Compose workflow remain unchanged.

Cloud Run: select the GitHub repo, main branch, **Dockerfile.cloudrun** as Dockerfile path, port 8080, request-based billing, min instances 0, max instances 1, concurrency 1, 2 GiB memory, 1 vCPU initially. Require authentication. This candidate is for single-user synthetic demo only: uploaded data and trained model are shared in-process and disappear on a cold restart; do not use real data or expose unrestricted public training. Cloud Build, Artifact Registry and network use can incur charges even within the Cloud Run compute allowance. Review billing and setup limits before creating any service or build trigger.

Local: `docker build -f Dockerfile.cloudrun -t intelliinspect-cloudrun .` then `docker run --rm -p 127.0.0.1:14200:8080 -e PORT=8080 intelliinspect-cloudrun`.
