# Check network changes before they go live

Uses Batfish to build a model of the whole network from its configs, then tests a change on the model instead of on real users.

It blocks a change if a config cannot be read, something refers to an ACL that does not exist, OSPF neighbors would not form, staff would lose the servers, or guests could reach Finance or Staff.

## Run it

Batfish needs [Docker](https://www.docker.com/products/docker-desktop/).

```powershell
python -m venv .venv
```
```powershell
.venv\Scripts\python -m pip install -r requirements.txt
```
```powershell
docker run -d --name batfish -p 9996:9996 batfish/allinone
```
```powershell
.venv\Scripts\python validate.py
```

The configs are in `snapshot/configs`. On GitHub, the same check runs on every pull request.

## Test it

These tests cover the pass and fail logic, and need no Docker.

```powershell
.venv\Scripts\python -m pytest
```

## Limits

**The check has not been run against a real Batfish server yet**, because Docker is not installed on the PC it was built on. The first GitHub run will do that, and may need small fixes.

## Learn it

[LESSON.md](LESSON.md) explains how it works, with exercises and interview questions.

## Credits

[Batfish and Pybatfish](https://github.com/batfish/pybatfish) (Apache-2.0) do the network analysis. Its notebooks are the best next thing to read.

Built with AI assistance.
