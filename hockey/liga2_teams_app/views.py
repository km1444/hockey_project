# from django.contrib.auth.decorators import login_required
from itertools import chain

from django.db.models import Sum
from django.shortcuts import get_object_or_404, render
from goalkeeper_liga2_app.models import GoalkeeperStatisticLiga2
from liga2_players_app.models import StatisticPlayer
from liga2_seasons_app.models import (
    TeamInTable1gr, TeamInTable2gr, TransitionTournament,
    TransitionWithoutPoints,
)
from rating.models import Team
from rating.secondary import all_team_major_l


def history_team(request, team):
    """ функция формирования содержимого страницы с историей команды """
    team_seasons_1 = TeamInTable1gr.objects.filter(
        team_name__title=team).select_related(
            'season',
            'team_name',
            'transition_tournament',
            'transition_tournament_without_points',
            'additional_tournament',
            'additional_tournament_second',
            'additional_tournament_without_points',
            'additional_tournament_without_points_second',
    ).order_by('-season__name')
    team_seasons_2 = TeamInTable2gr.objects.filter(
        team_name__title=team).select_related(
            'season',
            'team_name',
            'transition_tournament',
            'transition_tournament_without_points',
            'additional_tournament',
            'additional_tournament_second',
            'additional_tournament_without_points',
            'additional_tournament_without_points_second',
    ).order_by('-season__name')
    tran_tour = TransitionTournament.objects.filter(
        team_name__title=team).select_related(
            'season', 'team_name').order_by('-season__name')
    tran_tour_wo_points = TransitionWithoutPoints.objects.filter(
        team_name__title=team).select_related(
            'season', 'team_name').order_by('-season__name')
    team_seasons = sorted(
        chain(team_seasons_1, team_seasons_2, tran_tour, tran_tour_wo_points),
        key=lambda x: x.season.name, reverse=True
    )
    count_season = len(sorted_seasons(team_seasons))
    team = get_object_or_404(Team, title=team)
    present_in_major_l = False
    if str(team) in list(all_team_major_l.keys()):
        present_in_major_l = True
    context = {
        'team_seasons': sorted_seasons(team_seasons),
        # 'team_seasons': team_seasons,
        'team': team,
        'count_season': count_season,
        'end_word': end_word(count_season),
        'present_in_major_l': present_in_major_l,
        'header_team_season': show_leaders_team_season(team),
        'header_team_career': show_leaders_team_career(team)
    }
    template = 'liga2_teams/liga2_history_team.html'
    return render(request, template, context)


def show_leaders_team_season(team):
    query_list = StatisticPlayer.objects.filter(
        team__title=team).values(
            'name__id',
            'name__name',
            'season__name',
            'goal',
            'assist',
            'point',
            'penalty')
    # header_team_players_season = {
    #     'top_s_goal': query_list.order_by('-goal').first(),
    #     'top_s_point': query_list.order_by('-point').first(),
    # }
    # return header_team_players_season
    return {
        'top_s_goal': query_list.order_by('-goal').first(),
        'top_s_point': query_list.order_by('-point').first(),
    }


def show_leaders_team_career(team):
    query_list = StatisticPlayer.objects.filter(
        team__title=team).values(
            'name__id',
            'name__name').annotate(
                goal=Sum('goal'),
                point=Sum('point'))
    # header_team_players_career = {
    #     'top_goal': query_list.order_by('-goal').first(),
    #     'top_point': query_list.order_by('-point').first(),
    # }
    # return header_team_players_career
    return {
        'top_goal': query_list.order_by('-goal').first(),
        'top_point': query_list.order_by('-point').first(),
    }


def season_leaders(request, team):
    team = get_object_or_404(Team, title=team)
    query_list = StatisticPlayer.objects.filter(
        team__title=team).values(
            'name__id',
            'name__name',
            'season__name',
            'goal',
            'assist',
            'point',
            'penalty')
    top_10_goal = query_list.order_by('-goal')[:10]
    top_10_assist = query_list.order_by('-assist')[:10]
    top_10_point = query_list.order_by('-point')[:10]
    top_10_penalty = query_list.order_by('-penalty')[:10]
    context = {
        'top_10_goal': top_10_goal,
        'top_10_assist': top_10_assist,
        'top_10_point': top_10_point,
        'top_10_penalty': top_10_penalty,
        'team': team,
        'header_team_season': show_leaders_team_season(team),
        'header_team_career': show_leaders_team_career(team)
    }
    template = 'liga2_teams/liga2_season_leaders.html'
    return render(request, template, context)


def career_leaders(request, team):
    """Десятка лучших по основным показателям за карьеру
    в команде"""
    team = get_object_or_404(Team, title=team)
    query_list = StatisticPlayer.objects.filter(
        team__title=team).values(
            'name__id',
            'name__name').annotate(
                game=Sum('game'),
                goal=Sum('goal'),
                assist=Sum('assist'),
                point=Sum('point'),
                penalty=Sum('penalty')
    )
    goalkeeper_list = GoalkeeperStatisticLiga2.objects.filter(
        team__title=team).values(
            'name__id',
            'name__name').annotate(
                game=Sum('game')
    ).order_by('-game')[:10]
    top_10_game = query_list.order_by('-game')[:10]
    top_10_goal = query_list.order_by('-goal', 'game')[:10]
    top_10_assist = query_list.order_by('-assist', 'game')[:10]
    top_10_point = query_list.order_by('-point', '-goal')[:10]
    top_10_penalty = query_list.order_by('-penalty', 'game')[:10]
    context = {
        'top_10_game': top_10_game,
        'top_10_goal': top_10_goal,
        'top_10_assist': top_10_assist,
        'top_10_point': top_10_point,
        'goalkeeper_list': goalkeeper_list,
        'top_10_penalty': top_10_penalty,
        'team': team,
        'header_team_season': show_leaders_team_season(team),
        'header_team_career': show_leaders_team_career(team)
    }
    template = 'liga2_teams/liga2_career_leaders.html'
    return render(request, template, context)


def all_players_on_team(request, team):
    team = get_object_or_404(Team, title=team)
    total_points_for_players = StatisticPlayer.objects.filter(
        team__title=team).values(
            'name__id', 'name__name').annotate(
                games=Sum('game'),
                goals=Sum('goal'),
                assists=Sum('assist'),
                points=Sum('point'),
                penalty=Sum('penalty')).order_by(
                    '-points', '-goals', 'games')
    template = 'liga2_teams/liga2_all_players_on_team.html'
    context = {
        'page_obj': total_points_for_players,
        'team': team,
        'header_team_season': show_leaders_team_season(team),
        'header_team_career': show_leaders_team_career(team)
    }
    return render(request, template, context)


def first_league_team_goalkeepers(request, team):
    team = get_object_or_404(Team, title=team)
    goalkeeper_list = GoalkeeperStatisticLiga2.objects.filter(
        team__title=team).values(
            'name__id', 'name__name').annotate(
                games=Sum('game'),
                goals=Sum('goal_against'),
                penalty=Sum('penalty')).order_by('-games')
    template = 'liga2_teams/liga2_team_goalkeepers.html'
    context = {
        'page_obj': goalkeeper_list,
        'team': team,
        'header_team_season': show_leaders_team_season(team),
        'header_team_career': show_leaders_team_career(team),
        'title': 'Вратари команды первой лиги'
    }
    return render(request, template, context)


def end_word(count_season: int) -> str:
    if count_season in [1, 21, 31, 41]:
        return ''
    elif count_season in [2, 3, 4, 22, 23, 24, 32, 33, 34, 42, 43, 44]:
        return 'а'
    else:
        return 'ов'


def sorted_seasons(list_season: list) -> list:
    list_season_new = []
    list_str = []
    for _ in list_season:
        if str(_) not in list_str:
            list_str.append(str(_))
            list_season_new.append(_)
    return list_season_new
