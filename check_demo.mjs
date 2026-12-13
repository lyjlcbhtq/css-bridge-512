// Validate the offline explainer without starting or automating a browser.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import { runInNewContext } from 'node:vm';

const doc = readFileSync(new URL("./explain.html",import.meta.url),"utf8");
const source = doc.split('<script id="math">')[1].split('</script>')[0];
const demo = runInNewContext(source + '\nBridge;', {}, {timeout:800});
const report = JSON.parse(readFileSync(new URL("./construction.json",import.meta.url),"utf8"));
const h = Buffer.alloc(37*512);
for (let j=0;j<512;j++) {
    const hits=demo.support(j);
    assert.ok(hits.length && hits.length<=3);
    for(const r of hits) {
        assert.ok(r>=0 && r<37 && Number.isInteger(r));
        assert.equal(h[512*r+j],0);
        h[512*r+j]=1;
    }
}
assert.equal(createHash("sha256").update(h).digest('hex'),report.h_row_major_sha256);
assert.equal(demo.binaryRank(),37);
for(const kind of ["x","z"]) {
    const points=demo.fixed[kind];
    assert.deepEqual(Array.from(points),report[kind]);
    for(let m=0;m<16;m++) {
        const active=points.filter((x,i)=>m&(1<<i));
        const lit=demo.observe(active).lit;
        assert.equal(lit.length===0, m===0 || m===15);
        for(let r=0;r<37;r++){
            const expected=active.reduce((s,j)=>s^h[r*512+j],0);
            assert.equal(lit.includes(r),!!expected);
        }
    }
}
assert.deepEqual(Array.from(demo.fixed.x).filter(j=>demo.fixed.z.includes(j)),[0]);
for (const j of [512,-1,1.1,NaN]) assert.throws(()=>demo.support(j));
assert.equal(doc.includes('http:'),false);
assert.equal(doc.includes('https:'),false);
console.log("512 columns, rank 37, 32 interactive subsets and 4 invalid positions verified");
