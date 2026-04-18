import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import AppLayout from '../components/Layout/AppLayout'
import LoginPage from '../pages/LoginPage'
import RegisterPage from '../pages/RegisterPage'
export const AppRouter = () => (<BrowserRouter><Routes><Route path='/' element={<Navigate to='/login' replace />} /><Route element={<AppLayout />}><Route path='/login' element={<LoginPage />} /><Route path='/register' element={<RegisterPage />} /></Route></Routes></BrowserRouter>)
