# 反例 m2_涟漪半径恒零

只改 `src/app.js` 一处：

```diff
- p.ripple_r = rippleRadius(u);
+ p.ripple_r = 0;
```
