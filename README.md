# testing_is_essential

**Demonstrating why software unit tests and e2e tests are CRITICAL when using GitHub Copilot**, especially for non-technical users.

## ⚠️ The Problem

When you don't understand code and use GitHub Copilot to generate it, subtle bugs can easily slip in:
- **Data loss** (duplicate handling errors)
- **Logic errors** (forgotten conditions, incorrect calculations)
- **Business rule violations** (pending transactions included by mistake)
- **Edge cases** (null handling, empty lists, negative values)

**Without tests, these bugs are invisible until they cause production problems.**

## ✅ The Solution

This project demonstrates how **comprehensive testing catches bugs that Copilot-generated code introduces**, giving you confidence even if you don't understand every line.

## 📊 What's Included

### Functions (No Classes/Dataclasses)
- **Data Creation**: `create_user()`, `create_transaction()`
- **Data Operations**: `merge_user_lists()`, `process_transactions()`, `update_user_balances()`
- **Data Analysis**: `generate_user_report()`, `filter_active_users()`, `get_user_by_email()`

### Example Inputs
Two real-world data sources with overlapping user IDs:
- **Database A**: Alice (ID 1), Bob (ID 2), Charlie (ID 3)
- **Database B**: Bob Updated (ID 2 - duplicate!), Diana (ID 4), Eve (ID 5)

### Transactions
6 sample transactions with various scenarios:
- Positive/negative amounts
- Pending vs confirmed
- Multiple users

## 🧪 Test Coverage

### **28 Unit Tests** (`test_data_processor_unit.py`)
Each function has multiple focused tests covering:

| Function | Tests | What They Catch |
|----------|-------|-----------------|
| `merge_user_lists()` | 5 | Duplicate handling, data loss, negative IDs |
| `process_transactions()` | 5 | Pending transaction exclusion, empty lists, negative amounts |
| `update_user_balances()` | 5 | Overdraft prevention, balance calculations, data integrity |
| `generate_user_report()` | 5 | Average calculation errors, edge cases, empty lists |
| `filter_active_users()` | 4 | Threshold filtering, empty results |
| `get_user_by_email()` | 4 | Case-insensitive search, empty lists |

**Example Critical Tests:**
- ✅ Tests verify **first occurrence is kept** when merging duplicate user IDs
- ✅ Tests verify **pending transactions are excluded** from balance calculations
- ✅ Tests verify **overdrafts are prevented** (balance can't go negative)
- ✅ Tests verify **average is calculated correctly** (not just summed)
- ✅ Tests verify **email search is case-insensitive**

### **10 End-to-End Tests** (`test_data_processor_e2e.py`)
Integration tests covering complete workflows:

| Test Class | Tests | Scenarios |
|-----------|-------|-----------|
| Complete Workflow | 4 | Full merge→transaction→update→report pipeline |
| Real-World Scenarios | 3 | Multi-source consolidation, pending handling, complex data |
| Error Handling | 3 | Invalid data detection, balance validation |

**Why E2E Tests Matter:**
- Unit tests pass ✅ but functions break when combined
- E2E tests catch **interaction bugs** between functions
- Example: Transaction exclusion works alone, but fails in the complete workflow

## 🚀 Running the Project

### View the Demo
```bash
python src/testing_is_essential/main.py
```

**Output shows:**
- User merging with duplicate handling
- Transaction processing with pending exclusion
- Balance updates with integrity checks
- Report generation with correct calculations
- All with explanations of where Copilot could fail ⚠️

### Run Unit Tests
```bash
pytest tests/test_data_processor_unit.py -v
```

### Run E2E Tests
```bash
pytest tests/test_data_processor_e2e.py -v
```

### Run All Tests with Coverage
```bash
pytest tests/ -v --cov=src/testing_is_essential --cov-report=html
```

## 📝 Key Takeaways

### For Non-Technical Users with Copilot:

1. **You DON'T need to understand every line of code**
   - But you DO need tests to verify it works

2. **Tests are your safety net** 🛡️
   - They catch bugs automatically
   - They document expected behavior
   - They give confidence in Copilot-generated code

3. **Test types both matter:**
   - **Unit tests**: Verify individual functions (28 tests)
   - **E2E tests**: Verify complete workflows (10 tests)
   - Together = comprehensive coverage

4. **Write tests FIRST, then ask Copilot to implement**
   - Tests define what "correct" means
   - Copilot code must pass your tests
   - Bugs are caught before production

### For Each Function Ask Copilot to Handle:
- ✅ Happy path (normal cases)
- ✅ Edge cases (empty, null, negative)
- ✅ Error cases (invalid data)
- ✅ Integration (works with other functions)

## 📂 Project Structure

```
src/testing_is_essential/
├── __init__.py
├── main.py                    # Demo script showing full workflow
└── data_processor.py          # Core functions (no classes!)
    ├── create_user()
    ├── create_transaction()
    ├── merge_user_lists()     # ⚠️ Duplicate handling
    ├── process_transactions() # ⚠️ Pending exclusion
    ├── update_user_balances() # ⚠️ Overdraft prevention
    ├── generate_user_report() # ⚠️ Calculations
    ├── filter_active_users()
    └── get_user_by_email()           # ⚠️ Case sensitivity

tests/
├── conftest.py                # Test fixtures (sample data)
├── test_data_processor_unit.py   # 28 unit tests
├── test_data_processor_e2e.py    # 10 end-to-end tests
└── test_file.py               # Basic example test
```

## 🎯 Lessons Learned

| Bug Type | Without Tests | With Tests |
|----------|--------------|-----------|
| Data loss (overwrites) | 🚨 Silently corrupts data | 🛑 Test fails immediately |
| Logic errors (conditions) | 🚨 Wrong calculations | 🛑 Test catches mismatch |
| Missing validations | 🚨 Overdrafts allowed | 🛑 Test prevents invalid state |
| Edge cases | 🚨 Random crashes | 🛑 All cases covered |
| Integration bugs | 🚨 Functions work alone but break together | 🛑 E2E test catches it |

## 💡 Why This Matters for Copilot Users

GitHub Copilot is trained on production code—some of which has bugs!

**Scenario:** You ask Copilot: _"merge two user lists keeping first occurrence"_

Without tests, Copilot might generate:
```python
# ❌ WRONG - Overwrites first with second!
result = {}
for user in users1:
    result[user["id"]] = user
for user in users2:
    result[user["id"]] = user  # Overwrites! 💥
```

With tests, that code **fails immediately**:
```
✓ test_merge_keeps_first_occurrence_on_duplicate FAILED
  AssertionError: Should keep first occurrence's data
```

## 📚 Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [GitHub Copilot Official Docs](https://github.com/features/copilot)
- [Python Testing Best Practices](https://realpython.com/python-testing/)

---

**Remember:** Tests are not optional when using AI code generation. **They're essential.** 🛡️


### Git setup
Some of these settings should always be on to get the best git experience. Others are highly controversial. To learn more, read [this blog](https://blog.gitbutler.com/how-git-core-devs-configure-git).

#### Always a good idea
```git config --global user.name "Your Name"```
```git config --global user.email "you@example.com"```
```git config --global core.editor "code --wait"```
<!-- ``git config --global column.ui auto`` -->
``git config --global branch.sort -committerdate``
``git config --global tag.sort version:refname``
``git config --global init.defaultBranch main``
``git config --global diff.algorithm histogram``
``git config --global diff.mnemonicPrefix true``
``git config --global diff.renames true``
``git config --global diff.colorMoved plain``
``git config --global push.autoSetupRemote true``
``git config --global push.default simple # (default since 2.0)``
``git config --global push.followTags true``
``git config --global fetch.prune true``
``git config --global fetch.pruneTags true``
``git config --global fetch.all true``


#### Sometimes a good idea
``git config --global help.autocorrect prompt``
``git config --global commit.verbose true``
``git config --global rerere.enabled true``
``git config --global rerere.autoupdate true``
``git config --global rebase.autoSquash true``
``git config --global rebase.autoStash true``
<!-- git config --global merge.conflictstyle zdiff3 -->
<!-- git config --global pull.rebase true -->
``git config --global core.fsmonitor true``
``git config --global core.untrackedCache true``

### Git Hooks
To setup git hooks (check commit message setup, only allow rebase to feature-branches and merge to main), use the following line:
```git config core.hooksPath hooks```

### GitHub Secrets

To keep your project secure, you must configure the following GitHub repository secrets:
- GITHUB_TOKEN

You can add these in:

GitHub → Settings → Secrets and variables → Actions → New repository secret


## Installation
Getting started running code in this project is easy.

1. First, clone the repository:
    ```bash
    git clone <<repository_url>>
    cd testing_is_essential
    ```


2. This project uses `uv` as dependency manager, make sure you have `uv` installed. You can find installation instructions [here](https://uv.dev/).
3. You might have to run the following to make sure uv is installed in path:
    ```bash
    uv tool install uv
    uv tool update-shell
    ```
    or
    ```bash
    pip install uv
    uv tool update-shell
    ```

4. Then, install the dependencies:
    ```bash
    uv sync
    ```

5. Restart your vscode instance. This should activate the environment automatically in the console and in vscode.

6. If you want to use pre-commit hooks, you have to install them with the following command:
    ```bash
    pre-commit install --hook-type pre-commit --hook-type commit-msg
    ```



You are now ready to run code in this project!

## Acknowledgements

Created using [python mlops template](https://github.com/AndersHenriksen-dev/python_mlops_cookiecutter_template),
a [cookiecutter template](https://github.com/cookiecutter/cookiecutter) for getting started with python and CI/CD.
