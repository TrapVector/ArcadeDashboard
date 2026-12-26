"""The one service layer. Every action goes through here.

An action updates the current-state tables and inserts one business event in the same
transaction. No other code writes to the tables. The first services arrive in M1 task 4.
"""
