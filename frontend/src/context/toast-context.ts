import { createContext, useContext } from 'react'

export const ToastContext = createContext<(message: string) => void>(() => {})

/** Show a short success message. */
export const useToast = () => useContext(ToastContext)
