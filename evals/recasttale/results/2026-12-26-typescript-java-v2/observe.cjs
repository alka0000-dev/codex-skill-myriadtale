const { withTimeout, Mutex, Semaphore } = require(process.cwd() + '/lib');
const results = {};
async function main() {
    for (const op of ['acquire', 'waitForUnlock']) {
        for (const sem of [false,true]) {
            for (const weight of [undefined,-1,0,1,2]) {
                for (const priority of [undefined,0,5]) {
                    const lock = sem ? new Semaphore(3) : new Mutex();
                    const trace = [];
                    const original = lock[op].bind(lock);
                    lock[op] = (...args) => { trace.push(args.map(String)); return original(...args); };
                    let sync = true;
                    try {
                        const p = withTimeout(lock, 1000)[op](weight, priority);
                        sync = false;
                        const ticket = await p;
                        trace.push(Array.isArray(ticket) ? ticket[0] : typeof ticket);
                        if (ticket) (Array.isArray(ticket) ? ticket[1] : ticket)();
                        trace.push(lock.isLocked());
                    } catch(e) {trace.push(sync, e.message)}
                    results[[op,sem,weight,priority].join('/')] = trace;
                }
            }
        }
        for (const priorities of [[0,0,0],[1,2,1],[2,1,2],[-1,0,-1]]) {
            const sem = new Semaphore(0), order = [];
            const jobs = priorities.map((p,i) => sem[op](1,p).then(() => order.push(i)));
            sem.release(3);
            await Promise.all(jobs);
            results[op + '/' + priorities] = order;
        }
    }
    console.log(JSON.stringify(results));
}
main().catch(e=>{console.error(e);process.exitCode=1});
