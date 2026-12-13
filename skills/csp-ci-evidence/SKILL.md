---
name: csp-ci-evidence
description: 用于 GitHub Actions 无 job、日志 404、runner 排队、失败或重复构建。 Use for missing jobs, log access and CI cost investigations.
---

# CI 失败与成本 | CI failures and cost

记下提交、run、attempt、工作流、runner 和首个失败步骤。先从 run 对象读取 `run_attempt`，并将该 attempt 用于 run、jobs 和 check-run annotations。rerun 后不要把不同 attempt 的 jobs、日志或 annotations 拼在一起。

```text
gh api repos/<owner>/<repo>/actions/runs/<run-id> --jq '{id,run_attempt,head_sha,status,conclusion,event}'
gh run view <run-id> --repo <owner>/<repo> --attempt <attempt-number> --json attempt,headSha,status,conclusion,url
gh api "repos/<owner>/<repo>/actions/runs/<run-id>/attempts/<attempt-number>/jobs?per_page=100" --paginate --jq '.jobs[] | {id,run_attempt,check_run_url,name,status,conclusion}'
gh api "repos/<owner>/<repo>/check-runs/<check-run-id>/annotations?per_page=100" --paginate
```

`attempt-number` 取自 `run_attempt`。attempt jobs 与 annotations 查询都要分页。逐个从该 attempt 返回的 `check_run_url` 取 check-run id，再查对应 annotations。job id、run id 和 check-run id 不能互换。需要 fine-grained token 时，记录 Actions `read` 与 Checks `read` 权限是否满足。认证或接口失败表示取证通道未就绪，不能当成“没有 job”或账户额度结论。

若没有步骤启动，查看检查注释、权限和 runner 状态，与一次可比的成功运行对照；没有日志不能证明配额用尽。

把日志 404、零步骤和排队记录作为待解释现象，核对实际 run/attempt、job、annotations、权限、runner 可用状态及日志保留信息。单个 404 或短时排队不能证明付款或额度限制。

改缓存或路径过滤前，从工作流追到脚本和实际输入。分别验证命中和未命中的情况，确认测试确实执行。区分运行时间、计费分钟和实付费用。

按场景查找：[任务示例 / Worked examples](references/applied-methods.md)。

## English

Record the commit, run, attempt, workflow, runner and first failing step. Read `run_attempt` from the run object, then use that same attempt for the run, jobs and check-run annotations. Do not combine jobs, logs or annotations from different attempts after a rerun.

```text
gh api repos/<owner>/<repo>/actions/runs/<run-id> --jq '{id,run_attempt,head_sha,status,conclusion,event}'
gh run view <run-id> --repo <owner>/<repo> --attempt <attempt-number> --json attempt,headSha,status,conclusion,url
gh api "repos/<owner>/<repo>/actions/runs/<run-id>/attempts/<attempt-number>/jobs?per_page=100" --paginate --jq '.jobs[] | {id,run_attempt,check_run_url,name,status,conclusion}'
gh api "repos/<owner>/<repo>/check-runs/<check-run-id>/annotations?per_page=100" --paginate
```

Get `attempt-number` from `run_attempt`. Paginate both attempt-jobs and annotations queries. Extract each check-run ID from the `check_run_url` returned for that attempt, then query its annotations. Job IDs, run IDs and check-run IDs are not interchangeable. When a fine-grained token is required, record whether Actions `read` and Checks `read` permissions are available. Authentication or API failure means the evidence channel is unavailable, not that there were no jobs or that a quota was exhausted.

If no step started, inspect check annotations, permissions and runner availability, then compare a similar successful run. Missing logs alone do not establish a quota problem.

Treat a log 404, zero steps or a queued run as an observation to explain. Check the actual run/attempt, jobs, annotations, permissions, runner availability and log-retention state. One 404 or a short queue does not prove a billing or quota limit.

Trace scripts and build inputs before changing cache keys or path filters. Exercise both a hit and a miss and confirm tests actually ran. Separate runtime, billed minutes and actual charges.
