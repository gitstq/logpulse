# Contributing to LogPulse

Thank you for your interest in contributing to LogPulse! This document provides guidelines and instructions for contributing.

## 🌟 Ways to Contribute

- **Report bugs** - Submit issues for any bugs you find
- **Suggest features** - Share your ideas for new features
- **Improve documentation** - Help make our docs better
- **Submit pull requests** - Contribute code improvements

## 🐛 Reporting Bugs

When reporting bugs, please include:

1. **Description** - Clear description of the bug
2. **Steps to reproduce** - Detailed steps to reproduce the issue
3. **Expected behavior** - What you expected to happen
4. **Actual behavior** - What actually happened
5. **Environment** - Python version, OS, etc.
6. **Log samples** - If applicable, include sample log lines

## 💡 Suggesting Features

Feature suggestions are welcome! Please:

1. Check if the feature has already been suggested
2. Provide a clear description of the feature
3. Explain the use case and benefits
4. Include examples if possible

## 🔧 Development Setup

```bash
# Clone the repository
git clone https://github.com/gitstq/logpulse.git
cd logpulse

# Run tests
python test_logpulse.py

# Test the CLI
python logpulse.py --help
```

## 📝 Code Style

- Follow PEP 8 guidelines
- Use meaningful variable names
- Add docstrings to functions and classes
- Keep functions focused and small
- Write tests for new features

## 🔄 Pull Request Process

1. **Fork** the repository
2. **Create a branch** for your changes
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes** following code style guidelines
4. **Test your changes**
   ```bash
   python test_logpulse.py
   ```
5. **Commit your changes** using conventional commits
   ```
   feat: add new pattern detector
   fix: resolve timestamp parsing issue
   docs: update installation instructions
   ```
6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```
7. **Open a Pull Request** with a clear description

## 📋 Commit Message Format

We use [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` - New features
- `fix:` - Bug fixes
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting, etc.)
- `refactor:` - Code refactoring
- `test:` - Adding or updating tests
- `chore:` - Maintenance tasks

## ✅ Code Review Checklist

Before submitting a PR, ensure:

- [ ] Code follows PEP 8 style
- [ ] All tests pass
- [ ] New features have tests
- [ ] Documentation is updated
- [ ] Commit messages follow convention
- [ ] No unnecessary dependencies added

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to LogPulse! 🎉
