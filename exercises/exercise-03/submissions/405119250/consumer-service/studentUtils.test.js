const { test } = require('node:test');
const assert = require('node:assert/strict');
const { getStudents, countStudents } = require('./utils/studentUtils');

test('countStudents counts records and handles an empty list', () => {
    assert.equal(countStudents([{ id: 1 }, { id: 2 }]), 2);
    assert.equal(countStudents([]), 0);
});

test('getStudents fetches and parses a JSON response', async (t) => {
    const original = global.fetch;
    t.after(() => { global.fetch = original; });
    global.fetch = async (url) => {
        assert.equal(url, 'http://127.0.0.1:8000/students');
        return new Response(JSON.stringify([{ id: 1 }]), { status: 200 });
    };
    assert.deepEqual(await getStudents(), [{ id: 1 }]);
    global.fetch = async () => new Response(null, { status: 503 });
    await assert.rejects(getStudents(), /503/);
});
