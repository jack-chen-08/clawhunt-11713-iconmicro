# 反例 m1_按下缩放改线性

只改 `src/app.js` 一处：

```diff
- return 1 - F.spring_amp * Math.exp(-F.spring_decay * u) * Math.sin(2 * Math.PI * F.spring_cycles * u);
+ return 1 - 0.16 * u;
```
