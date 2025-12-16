#!/usr/bin/env python3
# the line above lets us run this as a script without the python command


import argparse
import json
import os
import typer
# my imported module added import typer  because it functions like a cli tool

app = typer.Typer()


@app.command()
def load_todo_list(TODO):
    if not os.path.exists(TODO.json):
        return []
    with open(TODO.json, 'r') as file:
        return json.load(file)


@app.command()
def save(TODO, dos):
    with open(TODO, 'w') as file:
        json.dump(dos, file, indent=2)


@app.command()
def get_next_id(dos):
    if not dos:
        return 1
    return max(todo['id'] for todo in dos) + 1


@app.command()
def add_todo(TODO, category, description):
    dos = load_todo_list(TODO)
    new = {
        'id': get_next_id(dos),
        'category': category,
        'description': description,
        'status': 'incomplete',

    }
    dos.append(new)
    save(TODO, dos)
    print(f"Added Task #{new['id']}: {description}")


@app.command()
def list_todos(TODO):
    dos = load_todo_list(TODO)

    if not dos:
        print("TASK NOT FOUND")
        return

    print(f"\n{'='*80}")
    print(f"TODO List: {TODO}")
    print(f"{'='*80}\n")

    for do in dos:
        status_symbol = {
            'incomplete': '☐',
            'in progress': '◐',
            'complete': '☑'
        }.get(do['status'], '?')  # converted escape sequence into unicode

        print(
            f"{status_symbol} #{do['id']} [{do['category']}] - {do['status'].upper()}")
        print(f" {do['description']}")
        print("Created")
        print()


@app.command()
def update_status(TODO, do_id, new_status):
    dos = load_todo_list(TODO)

    for do in dos:
        if do['id'] == do_id:
            old_status = do['status']
            do['status'] = new_status
            save(TODO, dos)
            print(
                f"Updated task #{do_id} status: {old_status} has been changed to {new_status}")
            return

    print(f"Error: unable to locate task item #{do_id} ")


@app.command()
def update_todo(TODO, do_id, category=None, description=None):
    dos = load_todo_list(TODO)

    for todo in dos:
        if todo['id'] == do_id:
            if category:
                todo['category'] = category
                print(f"Updated Task #{do_id} category to: {category}")
            if description:
                todo['description'] = description
                print(f"Updated Task #{do_id} description to: {description}")
            save(TODO, dos)
            return

    print(f"Error: Task item #{do_id} not found")


@app.command()
def delete_todo(TODO, do_id):
    dos = load_todo_list(TODO)

    original_count = len(dos)
    tasks = [do for do in dos if do['id'] != do_id]

    if len(tasks) < original_count:
        save(TODO, dos)
        print(f"Deleted task #{do_id}")
    else:
        print(f"Error: task #{do_id} not found")
# defined command functions


def main():
    parser = argparse.ArgumentParser(
        description='TODO List CLI TOOL for Task Management',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''Examples:
\n list
\n add "RUN ERRANDS" "CHANGE BED lINEN" "FININSH HOMEWORK"
\n status 21 complete
\n update 25 --description "Finish assignment"
\n list --list-name work.json'''
    )

    parser.add_argument(
        '--list-name',
        default='TODO.json',
        help='Name of the TODO list file (default: TODO.json)'
    )  # my positional arguments

    subparsers = parser.add_subparsers(
        dest='command', help='Available commands')

    list_parser = subparsers.add_parser('list', help='Display all TODO items')

    add = subparsers.add_parser('add', help='Add a new task')
    add.add_argument('category', help='Category or topic of the task')
    add.add_argument('description', help='Description of the task')

    status = subparsers.add_parser(
        'status', help='Change the status of a TODO item')
    status.add_argument('id', type=int, help='ID of task')
    status.add_argument(
        'new_status',
        choices=['incomplete', 'in progress', 'complete'],
        help='New status for task'
    )

    update = subparsers.add_parser('update', help='Update task')
    update.add_argument('id', type=int, help='ID of task')
    update.add_argument('--category', help='give new category')
    update.add_argument('--description', help='give new description')

    delete = subparsers.add_parser('delete', help='Delete a task')
    delete.add_argument(
        'id', type=int, help='ID of task to delete')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    filename = args.list_name

    if args.command == 'add':
        add_todo(filename, args.category, args.description)
    elif args.command == 'list':
        list_todos(filename)
    elif args.command == 'status':
        update_status(filename, args.id, args.new_status)
    elif args.command == 'update':
        if not args.category and not args.description:
            print("Error: provide --category and/or --description to update")
            return
        update_todo(filename, args.id, args.category, args.description)
    elif args.command == 'delete':
        delete_todo(filename, args.id)
    # defining how the main script is carried out


if __name__ == '__main__':
    main()
    # execution of the main script
