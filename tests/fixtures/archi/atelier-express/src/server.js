const express = require('express');
const app = express();
app.use('/api', require('./routes/reservations'));
app.get('/sante', (req, res) => res.send('ok'));
app.listen(3000);
