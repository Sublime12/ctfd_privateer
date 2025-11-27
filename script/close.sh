issue_number=$(git branch --show-current | sed 's/feat\///' | sed 's/-.*//')

if [[ $issue_number =~ ^[0-9]+$ ]]; then
    has=$(git log --grep "chore: closes the issue $issue_number" --pretty=%h)
    echo $has
    lines=$(printf "$has" | wc -c)
    if [ $lines -eq 0 ]; then
        git commit --allow-empty -m "chore: closes the issue $issue_number" -m "Closes #$issue_number"
    else
        echo "a commit already closes the issue"
    fi

    exit 0
fi

echo "branch does not follow the standard feat/issue-.*"
exit 1
