// lib/auth-server.js
import { betterAuth } from "better-auth";

const auth = betterAuth({
  database: {
    provider: "sqlite",
    url: process.env.DATABASE_URL || "./db.sqlite",
  },
  // JWT configuration for token issuance
  secret: process.env.JWT_SECRET || "fallback-secret-for-development",
  // Enable JWT token issuance
  socialProviders: {
    // No OAuth providers as per requirements
  },
  emailAndPassword: {
    enabled: true,
  },
  // Session configuration
  session: {
    expiresIn: 7 * 24 * 60 * 60 * 1000, // 7 days in milliseconds
    updateAge: 24 * 60 * 60 * 1000, // 24 hours in milliseconds
  },
});

export { auth };