import React, { createContext, useContext, useState, useEffect } from "react";
import { authApi, UserProfile } from "../api/authApi";

interface AuthContextType {
  user: UserProfile | null;
  token: string | null;
  isLoading: boolean;
  isLoggedIn: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string) => Promise<void>;
  logout: () => void;
  updateUser: (data: { username?: string; email?: string; password?: string }) => Promise<UserProfile>;
  deleteAccount: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("alphaml_token"));
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    let isMounted = true;
    if (token) {
      authApi.getMe()
        .then((profile) => {
          if (isMounted) setUser(profile);
        })
        .catch(() => {
          // Token expired or invalid
          if (isMounted) {
            localStorage.removeItem("alphaml_token");
            setToken(null);
            setUser(null);
          }
        })
        .finally(() => {
          if (isMounted) setIsLoading(false);
        });
    } else {
      setIsLoading(false);
    }
    return () => { isMounted = false; };
  }, [token]);

  const login = async (email: string, password: string) => {
    const res = await authApi.login(email, password);
    localStorage.setItem("alphaml_token", res.access_token);
    setToken(res.access_token);
    const profile = await authApi.getMe();
    setUser(profile);
  };

  const register = async (username: string, email: string, password: string) => {
    await authApi.register(username, email, password);
    await login(email, password);
  };

  const logout = () => {
    authApi.logout().catch(() => {});
    localStorage.removeItem("alphaml_token");
    setToken(null);
    setUser(null);
  };

  const updateUser = async (data: { username?: string; email?: string; password?: string }) => {
    const updated = await authApi.updateProfile(data);
    setUser(updated);
    return updated;
  };

  const deleteAccount = async () => {
    await authApi.deleteAccount();
    logout();
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isLoading,
        isLoggedIn: !!user,
        login,
        register,
        logout,
        updateUser,
        deleteAccount
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
};
