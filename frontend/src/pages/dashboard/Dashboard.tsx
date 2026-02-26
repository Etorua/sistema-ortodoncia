import React from 'react';
import { Box, Typography, Grid, Paper } from '@mui/material';

const Dashboard: React.FC = () => (
  <Box>
    <Typography variant="h4" mb={3}>Dashboard</Typography>
    <Grid container spacing={3}>
      <Grid item xs={12} md={4}>
        <Paper sx={{ p: 2 }}>
          <Typography variant="h6">Citas Hoy</Typography>
          <Typography variant="h3">5</Typography>
        </Paper>
      </Grid>
      <Grid item xs={12} md={4}>
        <Paper sx={{ p: 2 }}>
          <Typography variant="h6">Pacientes Activos</Typography>
          <Typography variant="h3">120</Typography>
        </Paper>
      </Grid>
      <Grid item xs={12} md={4}>
        <Paper sx={{ p: 2 }}>
          <Typography variant="h6">Ingresos Mes</Typography>
          <Typography variant="h3">$45k</Typography>
        </Paper>
      </Grid>
    </Grid>
  </Box>
);

export default Dashboard;
