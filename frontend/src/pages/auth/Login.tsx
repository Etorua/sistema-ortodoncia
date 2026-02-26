import React, { useState } from 'react';
import { Box, Button, TextField, Typography, Paper } from '@mui/material';
import { useAuth } from '../../context/AuthContext';

const Login: React.FC = () => {
  const { login } = useAuth();
  const [email, setEmail] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    login({ email });
  };

  return (
    <Box display="flex" justifyContent="center" alignItems="center" minHeight="100vh">
      <Paper sx={{ p: 4, maxWidth: 400, width: '100%' }}>
        <Typography variant="h5" mb={2}>Iniciar Sesión</Typography>
        <form onSubmit={handleSubmit}>
          <TextField 
            fullWidth 
            label="Email" 
            margin="normal" 
            value={email} 
            onChange={(e) => setEmail(e.target.value)} 
          />
          <TextField fullWidth label="Password" type="password" margin="normal" />
          <Button fullWidth variant="contained" type="submit" sx={{ mt: 2 }}>
            Ingresar
          </Button>
        </form>
      </Paper>
    </Box>
  );
};

export default Login;
