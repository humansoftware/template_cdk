# Local development setup

## 1. Node.js

The CDK CLI is a Node.js program. Install Node 22 through
[nvm](https://github.com/nvm-sh/nvm#installing-and-updating):

```bash
nvm install 22
nvm use 22
node -v
```

If `nvm` is not found after install, add the following to `~/.bashrc` (or
`~/.zshrc`) and reopen the terminal:

```bash
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
```

## 2. Python and dependencies

This app is written in Python. The project pins Python 3.12 in `Pipfile`.

```bash
pip install pipenv
pipenv install --deploy
```

`pipenv install --deploy` installs exactly the versions in `Pipfile.lock`;
without the lock file it resolves fresh versions, which can break a synth.

To use the interpreter directly:

```bash
pipenv run python --version
pipenv run python app.py
```

## 3. CDK CLI

```bash
npm install -g aws-cdk
cdk --version
```

## 4. Synthesize

Synthesis renders CloudFormation templates locally. It needs no AWS
credentials and no account:

```bash
pipenv run cdk synth
pipenv run cdk synth NetworkStack
```

Output lands in `cdk.out/`. Useful inspection commands:

```bash
pipenv run cdk list
pipenv run cdk diff
pipenv run cdk show
```

## 5. Deploy from your machine

Local deploys use your AWS credentials (IAM user / SSO), not the GitHub role:

```bash
pipenv run cdk deploy --all
pipenv run cdk deploy StorageStack --require-approval never
```

`cdk diff` shows what would change before you commit to it. Always read it.

## 6. Pass context values

Context comes from `cdk.json` or the command line:

```bash
pipenv run cdk synth -c stage=prod -c account=123456789012 -c region=eu-west-1
```

Use context for account-specific values (account id, region, stage). Never
hardcode them in the stacks, and never put secrets in `cdk.json` — it is
committed to git.

## 7. Troubleshooting

| Symptom | Fix |
| --- | --- |
| `CDK: stack not found` / `no credentials` | run `aws sts get-caller-identity`; re-run `aws sso login` if you use SSO |
| `This CDK deployment requires bootstrap` | `cdk bootstrap` in the target account+region |
| `jsii` / Python version errors | use Python 3.12 (`pipenv install --deploy`) |
| CDK CLI version mismatch | `npm install -g aws-cdk@latest` and check `cdk --version` |
| `pipenv: command not found` | `pip install pipenv` (or `pipx install pipenv`) |
