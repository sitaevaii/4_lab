import json
import datetime
from datetime import timedelta
import requests
import pandas as pd
from collections import defaultdict
from datetime import datetime as dt
import matplotlib.pyplot as plt
import os
import numpy as np
from  jira_client import get_all_issues
import utils


def hist1():
    jql_1='project=HDFS AND status=Closed ORDER BY createdDate'
    fields_1 = ['created', 'resolutiondate', 'status']
    data = get_all_issues(jql_1, fields =fields_1 , expand = "changelog",  cache_file = "1_all_issues.json")
    if not data:
        print("Нет данных для гистограмм")
        return

    open = []
    for issue in data:
        try:
            creating_date = issue['fields']['created']
            resolution_date = issue['fields']['resolutiondate']

            created = datetime.datetime.strptime(creating_date, '%Y-%m-%dT%H:%M:%S.%f%z')
            resolved = datetime.datetime.strptime(resolution_date, '%Y-%m-%dT%H:%M:%S.%f%z')
            open.append((resolved - created).total_seconds() / (60 * 60 * 24))

        except Exception as e:
            continue
    if not open:
        print("Нет данных для построения гистограмм")
        return

    plt.figure(figsize=(10, 6))
    plt.hist(open, bins=20, edgecolor='black', color='green')
    plt.title('Длительность периода задач в открытом состоянии')
    plt.xlabel('Время в открытом состоянии (дни)')
    plt.ylabel('Количество задач')
    plt.savefig('data/plots/task1.png', dpi=300, bbox_inches='tight')
    plt.show()

def diag2():
    jql_2 = 'project=HDFS AND status=Closed ORDER BY createdDate'
    fields_2 = ['created', 'resolutiondate', 'status']
    data = get_all_issues(jql_2, fields=fields_2, expand="changelog", cache_file="2_all_issues.json")

    if not data:
        print("Нет данных")
        return
    state_time = defaultdict(list)
    for issue in data:
        try:
            if 'changelog' not in issue:
                continue
            changelog = issue['changelog']['histories']
            if not changelog:
                continue

            created = dt.strptime(issue['fields']['created'], '%Y-%m-%dT%H:%M:%S.%f%z')
            resolved = dt.strptime(issue['fields']['resolutiondate'], '%Y-%m-%dT%H:%M:%S.%f%z')

            status_start_time = created
            current_status = None

            for change in sorted(changelog, key=lambda x: dt.strptime(x['created'], '%Y-%m-%dT%H:%M:%S.%f%z')):
                change_time = dt.strptime(change['created'], '%Y-%m-%dT%H:%M:%S.%f%z')

                for item in change['items']:
                    if item['field'] == 'status':
                        to_status = item['toString']

                        if current_status:
                            duration = (change_time - status_start_time).total_seconds() / (60 * 60 * 24)
                            if duration > 0:
                                state_time[current_status].append(duration)

                        current_status = to_status
                        status_start_time = change_time

            if current_status:
                time_in_state = (resolved - status_start_time).total_seconds() / (60 * 60 * 24)
                if time_in_state > 0:
                    if current_status not in state_time:
                        state_time[current_status] = []
                    state_time[current_status].append(time_in_state)

        except:
            continue

    # Фильтруем статусы с данными

    if not state_time:
        print("Недостаточно данных для графиков")
        return
    print(f"Ожидается {len(state_time)} графиков")
    for state, time in state_time.items():
        plt.hist(time, bins=20, edgecolor='black', color='green')
        plt.title(f'Статус = {state}')
        plt.xlabel('Длительность статуса')
        plt.ylabel('Количество задач')
        plt.savefig(f'data/plots/task2_{state}.png', dpi=300, bbox_inches='tight')
        plt.show()

def graf3():
    today = datetime.date.today()
    month_ago = today - timedelta(days=90)
    today, month_ago= today.strftime('%Y-%m-%d'), month_ago.strftime('%Y-%m-%d')
    jql_3 = f'project= HDFS AND  created>= {month_ago} AND created <= {today} ORDER BY createdDate'
    fields_3 = ['created', 'resolutiondate', 'status']
    data = get_all_issues(jql_3, fields=fields_3, expand="changelog", cache_file="3_all_issues.json")

    if not data:
        print("Нет данных для построения графика")
        return
    task_dates = defaultdict(lambda:{'opened': 0, 'closed': 0})

    for issue in data:
        creating_date = issue['fields']['created'][5:-18]
        task_dates[creating_date]['opened']+=1
        if issue['fields'].get('resolutiondate'):
            resolution_date = issue['fields'].get('resolutiondate')[5:-18]
            task_dates[resolution_date]['closed']+=1

    dates = sorted(task_dates.keys())
    opened = [task_dates[date]['opened']for date in dates]
    closed = [task_dates[date]['closed'] for date in dates]

    opened_cum = pd.Series(opened).cumsum()
    closed_cum = pd.Series(closed).cumsum()


    plt.figure(figsize=(12, 8))
    plt.subplot(2,1,1)
    plt.plot(dates, opened, label = ' opened',  color = 'red', marker = 'o')
    plt.plot(dates, closed,label = 'closed', color = 'green', marker = 'o')
    plt.legend()
    plt.xlabel("Дни")
    plt.ylabel("Открытые и закрыте задачи")
    plt.xticks(dates, rotation=45)
    plt.yticks(range(5))

    plt.subplot(2, 1, 2)
    plt.plot(dates, opened_cum, label='cumulative open', color='red', marker = 'o')
    plt.plot(dates, closed_cum,label = 'cumulative closed',  color='green', marker = 'o')
    plt.legend()
    plt.xlabel("Дни")
    plt.ylabel("Открытые и закрыте задачи")
    plt.xticks(dates, rotation=45)
    plt.savefig('data/plots/task3.png', dpi=300, bbox_inches='tight')
    plt.show()

def find_great_user():
    jql= 'project = HDFS ORDER BY createdDate'
    fields = ['assignee, reporter']
    data = get_all_issues(jql, fields=fields, expand="changelog", cache_file="great_user.json")
    if not data:
        print("Нет данных для анализа пользователей")
        return []
    user_tasks = defaultdict(int)
    for issue in data:
        if issue['fields'].get('assignee'):
            user_tasks[issue['fields']['assignee'].get('displayName', 'Unknown')] += 1
        if issue['fields'].get('reporter'):
            user_tasks[issue['fields']['reporter'].get('displayName', 'Unknown')] += 1

    top_30 = sorted(user_tasks.items(), key=lambda x: x[1], reverse=True)[:30]
    return top_30

def graf4():
    top_30 = find_great_user()
    if not top_30:
        print("Нет данных для построения графика")
        return
    names = [names for names, count in top_30]
    count = [count for names, count in top_30]
    plt.figure(figsize=(10, 6))
    plt.barh(names,count,  color='green')
    plt.xlabel('Количество задач')
    plt.ylabel('Имя пользователя')
    plt.title('Топ-30 активных пользователей')
    plt.savefig('data/plots/task4.png', dpi=300, bbox_inches='tight')
    plt.show()

def graf6():
    priorities = ['Trivial', 'Minor', 'Major', 'Critical', 'Blocker']
    count_prio = []
    for priority in priorities:
        jql_6 = f'project=HDFS AND priority = {priority}'
        fields_6= 'priority'
        data = get_all_issues(jql_6, fields=fields_6, expand="changelog", cache_file=f"5_priority_{priority}.json")
        if data:
            count_prio.append(len(data))
        else:
            count_prio.append(0)

    plt.figure(figsize=(8, 16))
    plt.plot(count_prio, color='green', marker='o')
    plt.title(f'График количество задач по степени серьезности')
    plt.xlabel('Приоритет')
    plt.ylabel('Количество задач')
    plt.yticks(count_prio, fontsize=6, rotation=45)
    x_list = [0, 1, 2, 3, 4]
    plt.xticks(x_list, labels=priorities)
    plt.savefig('data/plots/task5.png', dpi=300, bbox_inches='tight')
    plt.show()