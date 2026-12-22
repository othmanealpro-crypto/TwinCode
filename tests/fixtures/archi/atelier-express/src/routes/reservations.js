const router = require('express').Router();
const { prisma } = require('../db');
router.get('/reservations', async (req, res) => res.json(await prisma.reservation.findMany()));
router.post('/reservations/:id/confirmer', async (req, res) => res.json(await prisma.reservation.update({ where: { id: +req.params.id }, data: {} })));
module.exports = router;
