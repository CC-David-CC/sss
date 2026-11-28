const fs = require('node:fs');
const results = {};
const {retryDelay} = require(process.argv[2]);
let count=0, failed=0;
for (const base of [0, 1, 25, 100]) for (const cap of [0, 10, 100, 400, 999]) {
  let expected = Math.min(base, cap);
  for (let attempt=0; attempt<10; attempt++) {
    count++;
    let correct;
    try {
      correct = retryDelay(attempt,base,cap) === expected;
    } catch {
      correct = false;
    }
    results[`attempt=${attempt},base=${base},cap=${cap}`] = correct;
    if (!correct) failed++;
    expected = Math.min(cap, expected + expected);
  }
}
if (process.argv[3]) fs.writeFileSync(process.argv[3], JSON.stringify(results, null, 2) + '\n');
console.log(JSON.stringify({count,failed,passed:count-failed}));
process.exitCode=Number(failed>0);
