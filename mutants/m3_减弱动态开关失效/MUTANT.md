# 反例 m3_减弱动态开关失效

只改 `src/app.js` 一处：

```diff
- ST.reduced = !!b;
+ ST.reduced = false;
```
