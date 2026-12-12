const express = require('express');
const { getStudents, countStudents } = require('./utils/studentUtils');
const app = express();

app.get('/', (req, res) => {
    res.send('Welcome to Student Consumer Service');
});

app.get('/students', async (req, res) => {
    try {
        res.json(await getStudents());
    } catch (error) {
        res.status(502).json({ error: 'Student service is unavailable' });
    }
});

app.get('/students/count', async (req, res) => {
    try {
        const students = await getStudents();
        res.json({ count: countStudents(students) });
    } catch (error) {
        res.status(502).json({ error: 'Student service is unavailable' });
    }
});

app.listen(8001, '127.0.0.1', () => {
    console.log('Consumer Service is running on http://127.0.0.1:8001');
});
