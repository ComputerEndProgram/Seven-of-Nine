#!/usr/bin/env python3
"""
Generate a random session secret for Seven of Nine configuration.
"""
import secrets

if __name__ == "__main__":
    print("Generated session secret:")
    print(secrets.token_hex(32))
