#!/bin/bash

# Function to get the latest tag
get_latest_tag() {
  git describe --tags --abbrev=0 2>/dev/null
}

# Function to generate changelog
generate_changelog() {
  LATEST_TAG=$(get_latest_tag)
  if [ -z "$LATEST_TAG" ]; then
    echo "No tags found. Generating changelog from all commits."
    GIT_LOG_RANGE=""
  else
    echo "Generating changelog since tag: $LATEST_TAG"
    GIT_LOG_RANGE="$LATEST_TAG..HEAD"
  fi

  echo "# Changelog" > CHANGELOG.md
  echo "" >> CHANGELOG.md
  echo "## $(date +%Y-%m-%d)" >> CHANGELOG.md
  echo "" >> CHANGELOG.md

  {
    echo "### Added"
    git log --pretty=format:"- %s" $GIT_LOG_RANGE | grep -i "feat:" | sed "s/feat: //"
    echo ""

    echo "### Fixed"
    git log --pretty=format:"- %s" $GIT_LOG_RANGE | grep -i "fix:" | sed "s/fix: //"
    echo ""

    echo "### Changed"
    git log --pretty=format:"- %s" $GIT_LOG_RANGE | grep -i -E "chore:|refactor:|perf:|style:" | sed -E "s/(chore|refactor|perf|style): //"
    echo ""

    echo "### Removed"
    git log --pretty=format:"- %s" $GIT_LOG_RANGE | grep -i -E "BREAKING CHANGE:|revert:" | sed -E "s/(BREAKING CHANGE|revert): //"
    echo ""
  } >> CHANGELOG.md

  echo "Changelog generated in CHANGELOG.md"
}

generate_changelog
