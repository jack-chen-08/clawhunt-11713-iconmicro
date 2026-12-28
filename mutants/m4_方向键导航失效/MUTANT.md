# 反例 m4_方向键导航失效

只改 `src/app.js` 一处：

```diff
- if (k === 'ArrowRight') { next = (i % cols === cols - 1) ? i : i + 1; }
    else if (k === 'ArrowLeft') { next = (i % cols === 0) ? i : i - 1; }
    else if (k === 'ArrowDown') { next = (i + cols < n) ? i + cols : i; }
    else if (k === 'ArrowUp') { next = (i - cols >= 0) ? i - cols : i; }
+ if (k === 'ArrowRight') { next = i; }
    else if (k === 'ArrowLeft') { next = i; }
    else if (k === 'ArrowDown') { next = i; }
    else if (k === 'ArrowUp') { next = i; }
```
