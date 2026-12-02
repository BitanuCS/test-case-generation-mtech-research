Compared on the 3 bugs that every setting finished.

### Effectiveness

| Setting | Bugs detected (FDR) | Class line cov. (D4J) | Class branch cov. (D4J) | Major mutation | PIT mutation (class) | PIT mutation (method) | Method line cov. | Method branch cov. | Our mutants killed |
|---|---|---|---|---|---|---|---|---|---|
| full | 1/3 (33%) | 89% | 82% | 76% | 42% | 87% | 100% | 95% | 57% |
| a3test | 0/3 (0%) | - | - | - | - | - | - | - | - |
| advertest | 1/3 (33%) | 70% | 60% | 79% | 61% | 87% | 67% | 56% | - |
| assert5 | 0/3 (0%) | 74% | 70% | 52% | - | - | - | - | - |
| catlm | 0/3 (0%) | - | - | - | - | - | - | - | - |
| codet5 | 0/3 (0%) | - | - | - | - | - | - | - | - |
| evosuite | 1/3 (33%) | 84% | 87% | 59% | 74% | 83% | 83% | 67% | - |
| randoop | 1/3 (33%) | 85% | 82% | 65% | - | - | - | - | - |
| toga | 0/3 (0%) | 79% | 76% | 43% | - | - | - | - | - |

### Test quality and cost

| Setting | 1st try: syntax ok | 1st try: compile | 1st try: run w/o error | 1st try: pass | 1st try: oracle correctness | Valid tests / bug | Assertions / test | False alarms | Bug-encoding tests | AI calls / bug | Tokens / bug | Seconds / bug |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| full | 100% | 69% | 67% | 61% | 96% | 16.7 | 1.9 | 0 | 0 | 9.0 | 45514.0 | 119.7 |
| a3test | - | - | - | - | - | 0.0 | - | 0 | 0 | 0.0 | - | 11.9 |
| advertest | - | - | - | - | - | 51.0 | 2.0 | 0 | 0 | 98.0 | 208147.0 | 2847.0 |
| assert5 | - | - | - | - | - | 8.3 | - | 0 | 0 | 0.0 | - | 101.3 |
| catlm | - | - | - | - | - | 0.0 | - | 0 | 0 | 0.0 | - | 8.7 |
| codet5 | - | - | - | - | - | 0.0 | - | 0 | 0 | 0.0 | - | 10.9 |
| evosuite | - | - | - | - | - | 18.0 | 0.9 | 0 | 0 | 0.0 | - | 108.3 |
| randoop | - | - | - | - | - | 0.0 | - | 0 | 0 | 0.0 | - | 278.4 |
| toga | - | - | - | - | - | 14.0 | - | 0 | 0 | 0.0 | - | 127.4 |

