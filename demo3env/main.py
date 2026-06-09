from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from git import Repo
import subprocess
import os
import shutil
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class DeployRequest(BaseModel):
    repo_url: str

@app.get("/")
async def root():
    return {
        "message": "CI/CD Demo Backend Running"
    }

@app.post("/deploy")
async def deploy_project(
    request: DeployRequest
):
    repo_name = (
        request.repo_url
        .split("/")[-1]
        .replace(".git", "")
    )

    clone_path = (
        f"temp/{repo_name}"
    )

 #   if os.path.exists(
 #       clone_path
 #   ):
 #   shutil.rmtree(
 #       clone_path
 #   )

    Repo.clone_from(
        request.repo_url,
        clone_path
    )
    subprocess.run(
        ["npm.cmd", "install"],
        cwd=clone_path,
        capture_output=True,
        text=True
    )

    subprocess.run(
        ["npm.cmd", "run","build"],
        cwd=clone_path,
        capture_output=True,
        text=True
    )
    dockerfile_content = """
    FROM node:20

    WORKDIR /app

    COPY package*.json ./

    RUN npm install

    COPY . .

    EXPOSE 5173

    CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
    """

    with open(
            os.path.join(
                clone_path,
                "Dockerfile"
            ),
            "w"
    ) as f:
        f.write(
            dockerfile_content
        )

    print("Dockerfile generated")

  #  print("STDOUT:")
  #  print(result.stdout)

   # print("STDERR:")
   # print(result.stderr)

  #  print("RETURN CODE:")
  #  print(result.returncode)
    print(
        os.path.exists(
            os.path.join(
                clone_path,
                "Dockerfile"
            )
        )
    )
    compose_content = """
    services:
      app:
        build: .
        ports:
          - "5173:5173"
    """

    with open(
            os.path.join(
                clone_path,
                "compose.yaml"
            ),
            "w"
    ) as f:
        f.write(
            compose_content
        )

    print("compose.yaml generated")

    print(
        os.path.exists(
            os.path.join(
                clone_path,
                "compose.yaml"
            )
        )
    )
    result = subprocess.run(
        [
            "docker",
            "compose",
            "up",
            "--build",
            "-d"
        ],
        cwd=clone_path,
        capture_output=True,
        text=True
    )

    print("COMPOSE STDOUT:")
    print(result.stdout)

    print("COMPOSE STDERR:")
    print(result.stderr)

    print("COMPOSE RETURN CODE:")
    print(result.returncode)
    return {
        "status": "deployed",
        "repo": repo_name,
        "compose_return_code": result.returncode,
        "url": "http://localhost:5173"
    }