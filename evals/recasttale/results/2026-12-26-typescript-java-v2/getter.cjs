// Run from a candidate's ts/ directory. Excluded from the fixed benchmark.
require('ts-node/register/transpile-only');
const { Semaphore, withTimeout } = require(process.cwd() + '/src/index.ts');

async function probe(op, fail) {
    let reads = 0;
    const semaphore = new Semaphore(1);
    const getValue = semaphore.getValue.bind(semaphore);
    Object.defineProperty(semaphore, 'getValue', {
        get() {
            reads++;
            if (fail && reads === 2) throw new Error('second read');
            return getValue;
        },
    });
    try {
        const ticket = await withTimeout(semaphore, 100)[op](1, 2);
        if (ticket) ticket[1]();
        return {reads, result: 'ok'};
    } catch (e) {
        return {reads, result: e.message};
    }
}

async function run() {
    const data = {};
    for (const op of ['acquire', 'waitForUnlock']) {
        data[op] = [await probe(op, false), await probe(op, true)];
    }
    console.log(JSON.stringify(data));
}
run().catch(e => { console.error(e); process.exitCode = 1; });
