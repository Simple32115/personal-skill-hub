# Verification Matrix Template

| Task ID | Scenario | Check Type | Expected Result | Owner |
|---|---|---|---|---|
| T01 | happy path | API + DB | 主路径结果正确且关键状态落库 | 研发组员 |
| T01 | bad input | API | 校验被正确拒绝 | 研发组员 |
| T02 | callback path | api-test + log | 回调映射正确且日志可追踪 | 研发组员 |
| Link | end-to-end chain | regression case | 业务链路闭环，无跨卡断点 | QA |
