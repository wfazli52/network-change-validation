# Lesson: Check network changes before they go live

## The problem

Many outages come from planned changes. One wrong ACL line can cut off a building or let guests into the finance network. Software teams test before release, and this does the same for networks.

## How it works

1. **Snapshot**: all configs in one folder, including your change.
2. **Model**: Batfish works out the routes and ACL results as if it were the network. It never logs in to anything.
3. **Policy**: `POLICY` in `validate.py` states what must work and what must not, in terms of the business.
4. **Gate**: any failure exits with code 1, and GitHub then marks the pull request as failed.

A ping tests one packet. Batfish's reachability question searches every matching packet for one that gets through.

## The hole it found

The guest ACL started with `permit udp any eq bootpc any eq bootps`. It looks harmless, because guests need DHCP. But the second `any` includes Finance, and an ACL stops at the first match, so the deny lines below never saw that packet. A ping test would have passed. Batfish found it because it tries every protocol and port.

## Break it on purpose

1. In `snapshot/configs/DIST-A1.cfg`, delete `ip access-group GUEST-A-IN in`. The two guest checks should fail.
2. Rename the ACL at the top but not where it is used. The missing reference check should fail.

Undo both, then add a rule to `POLICY`, such as Guest cannot reach the management VLAN.

## Interview questions

**What is CI/CD for networks?** Configs live in Git, every change is a pull request, tests run automatically, and only passing changes are deployed.

**Why test things that should fail?** A network where everything reaches everything passes every "does it work" test. Security needs tests for what must be blocked.

**What can this not catch?** Bad cables, hardware faults, software bugs and traffic load. You still need a rollback plan.
