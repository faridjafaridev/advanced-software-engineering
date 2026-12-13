<?php

namespace App\Http\Controllers;

class HomeController extends Controller
{
    public function index()
    {
        return view('home', [
            'student'  => config('course.student'),
            'course'   => config('course.course'),
            'projects' => config('course.projects'),
            'chapters' => config('course.chapters'),
        ]);
    }

    public function project(string $slug)
    {
        $projects = collect(config('course.projects'));
        $project  = $projects->firstWhere('slug', $slug);

        abort_if(is_null($project), 404);

        return view('projects.show', [
            'student' => config('course.student'),
            'course'  => config('course.course'),
            'project' => $project,
            'others'  => $projects->where('slug', '!=', $slug),
        ]);
    }
}
