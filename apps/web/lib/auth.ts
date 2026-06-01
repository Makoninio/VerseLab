"use client";

export function setToken(token: string) {
  localStorage.setItem("verselab_token", token);
}

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("verselab_token");
}

export function removeToken() {
  localStorage.removeItem("verselab_token");
}

export function isLoggedIn(): boolean {
  return !!getToken();
}
