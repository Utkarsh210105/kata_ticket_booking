import type { User } from '../types'
import { api } from './client'

export interface Credentials {
  email: string
  password: string
}

export interface Registration extends Credentials {
  name: string
}

export const register = async (body: Registration) =>
  (await api.post<User>('/auth/register', body)).data

export const login = async (body: Credentials) =>
  (await api.post<{ access_token: string; user: User }>('/auth/login', body)).data

export const fetchMe = async () => (await api.get<User>('/auth/me')).data
