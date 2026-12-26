Uni Procekt: 

E-commerce Search Engine Project
Project overview
 
You are hired as a short-term consulting team by an online retail company to design, implement, and evaluate improvements to the site's search engine. The company seeks measurable gains in search result quality, although not assessed in this project, latency and operational costs can also be considered.
 
Use case
 
An e-commerce website has a catalog of products and has observed that customers frequently fail to find relevant products, leading to lost conversions. It remains unclear what could cause this problem. The website owners provide a set of product data and a set of queries for evaluation and want your team to investigate the problem and propose solutions.
 
Your team is tasked with investigating common reasons for poor search performance in the domain of product search, and to propose and implement improvements to the search engine. You will evaluate your proposed solutions using a set of held-out queries and relevance judgments, and present your findings to the client.
 
Objectives
 
Investigate common reasons for poor search performance in the domain of product search
Propose and implement improvements to the search engine
Evaluate your proposed solutions for a set of held-out queries using relevance judgments and log data
Present your findings to the client in a clear and actionable manner
 
Deliverables
 
Documentation of your investigation, proposed solutions, and evaluation results (i.e., lab book and final presentation slides)
Run files for the different search engine configurations you implemented
Implementation for your search engines
Relevance judgments and log data for the held-out queries 





Open Assigntments to do now: 


Assignment 3: Build search engines for e-commerce
Task: Develop a search system for e-commerce based on your plan
 
1. Implement the two search systems as per your project plan and submit the code.
2. Produce two run files for the development queries. One file for each of the two search engines you implemented.
3. Update your lab book if needed based on the runs produced.
All the runs will be used for the pooling for the offline evaluation. However, you need to specify which search engine you want to use for the online evaluation lab session in your lab book.

At this stage, your lab book should include:
Your project plan. If you made changes from the initial plan, document them.
A description of the indexing pipeline you implemented.
A description the retrieval methods used and their implementation.
GitHub repository link or name of the compressed folder containing the code for the search engine to be used for the online evaluation lab session.
 
Run file format
 
A run file is a text file with the following format:
query_id Q0 doc_id rank score run_tag
Where:
`query_id` is the query identifier.
`Q0` is a constant string (currently unused, but required to run `trec_eval`).
`doc_id` is the identifier of the product.
`rank` is the rank of the product in the search results list.
`score` is the similarity score computed by the system for this product. When your run is processed (to create judgment sets and to score it using `trec_eval`), the run will be sorted by decreasing score and the assigned ranks will be ignored. In particular, `trec_eval` will sort products with tied scores in an arbitrary order. If you want the precise ranking you submit to be used, that ranking must be reflected in the assigned scores, not the ranks.
`run_tag` is a name assigned to the run. Tags must be unique across both your own runs and all other participants' runs, so you may have to choose a new tag if the one you used is already taken.
 
Search engine implementation
 
A template repository is provided for the implementation of the search engines. Make sure to read the README file in the template repository for instructions on how to set up and run the search engine. In GitHub, you can directly create a new repository from the template by clicking on "Use this template" in the top right corner of the page, or you can download the template and work without version control. The submission of the code is either two links to your public GitHub repositories or two compressed folders containing the code for each system.
 
Resources
 
TREC 2024 Product Search Track
TREC 2024 Product Search corpus
Product catalogue: includes additional metadata. You can map items to the corpus using the `trecid` column, which corresponds to the `docid`. Note that the corpus titles and descriptions may differ slightly from those in the catalogue; you may use either version, as long as the `docid` remains aligned with the `trecid`.
TREC 2024 Product Search queries
Project template repository
 
Deliverables
 
Run files in a compressed folder (`runs_<teamname>.zip` or `runs_<teamname>.tar.gz`, where `<teamname>` is the name of your team) containing your two runs
Implementation of the search engines in public GitHub repositories or compressed folders (with your team name as a suffix) containing the code
Updated lab book as a PDF file, including the GitHub repository link or the compressed folder containing the code for the online evaluation lab session.
For large folders, you can upload them at: https://th-koeln.sciebo.de/s/Krs43F9b8xomPXK

 

Assignment 3 - Submission
Opened: Monday, 7 December 2026, 9:00 AM
Due: Monday, 4 January 2027, 11:59 PM
Make sure to follow naming convention for the submitted folders.

Grading
Self-contained documentation of the indexing pipeline and experiments (10 points)
Working search engines implementation (5 points)
Run files (5 points)

product-search-dev.qrels 

Links: 
https://github.com/irgroup-classrooms/dis17-stella-micro-template 
https://trec-product-search.github.io



Completed Assigntments: 
Assignment 2: Lab Book
Task: Document your plan for the e-commerce search engine project
 
The lab book should include:
 
1. A description of the use case.
2. A project outline which briefly describes your approach and the objectives you want to achieve.
3. Your two approaches should be based on
A coherent analysis of the use case, its resources, and its objectives.
Concepts from the information retrieval lectures. Additionally, you may refer to external literature.
Hints:
Use a query expansion strategy 
Compare different retrieval models
Augment original corpus with metadata
Compare different analysis pipeline 
Try re-ranking 
Your lab book is a living document that you should update throughout the course of the project to track your progress and decisions. 
 
Important: A simple pipeline with a standard analyzer for `title` and `description` fields and a BM25 retrieval model is not sufficient for the project.
 
Resources
 
TREC 2024 Product Search Track
Deliverable
 
Lab book as a PDF file
While reading your lab book, I should be able to understand:
What is the use case of the project? What makes this use case interesting with regard to this course? 
What resources are available to propose a solution to the problem (e.g., corpus of documents, queries, additional metadata)?
How would you build your product search engine based the available resources and the different elements to build a search engine that were discussed in class (including analysis pipeline, retrieval model, re-ranking)?
There is no restriction on the length of the document, I mainly focus on the content! 

Assignment 2 - Submission
Opened: Monday, 30 November 2026, 7:00 PM
Due: Monday, 14 December 2026, 11:59 PM
Grading

A comprehensive description of the use case (5 points)
A coherent project outline (5 points)   


comning Assigntments: 
Assignment 4: Systems Evaluation
This assignment is in-person and graded individually: you need to be present in both lab sessions to complete it.

After the first part, you will receive extended qrels for the development queries, i.e., the relevance assessments of pooled documents from your run files, so you can evaluate your search engine with more assessed documents. After the second part, you will get access to a dashboard showing the interleaving results and logging information, to gain additional insights into how your search engine performs. These results need to be included in your lab book for the final presentation.

Part 1: Offline evaluation (7.5 points)
January 11th, 2027

During this lab session, you will be asked to perform relevance assessments for a set of development queries. For each query, you will be presented with a list of retrieved products from the search engines implemented in Assignment 3 which you will assess for relevance.

The lab session is divided into two parts:

Introduction (15 minutes): Presentation of the annotation interface and instructions on how to perform the relevance assessments.
Relevance assessment (75 minutes): Annotate the retrieved products for a set of development queries. You will be asked to assess the relevance of each product for the given query using a 4-point scale:
0: Not relevant
1: Slightly relevant
2: Moderately relevant
3: Highly relevant

Part 2: Online evaluation (7.5 points)
January 18th, 2027

During this lab, you will perform an online evaluation of the selected search engines from Assignment 3. Your task is to complete 40 search queries using the Stella interface. The objective is to produce some logs and clicks that you can later analyze to evaluate the performance of your search engine.

The lab session is divided into two parts:

Introduction (15 minutes): Presentation of the online evaluation interface and instructions.
Online evaluation (75 minutes): Complete 40 search queries using the Stella interface. It is important that you click on products that are of interest to you, because you want to know more about them or consider buying them. Do not click randomly.
Assignment 5: Project Presentation
Task: Present your project to the class.

Your presentation should cover the following points:
The use case
Your indexing pipeline
The retrieval methods you implemented
The evaluation results of your top two runs
Discussion of what worked well or not, and what could be improved in the future

The presentation must be co-created by all members of the team, but it does not have to be presented by each of the team members. Here you are completely free and can decide for yourself whether everyone in the team, just a few or just one team member presents. However, everyone in the team will be asked about their part.

Presentation Guidelines
Number your slides for easy reference during the discussion
Avoid putting too much text on the slides; use bullet points and visuals where possible
Structure your presentation as if you are telling a story
Examples can be helpful to illustrate your points, but use them sparingly
Include partition of the work during the project

Deliverables
Slides for your presentation in PDF format, including a note on the team members' contributions.
Presentation of your project during the final workshop.
Final lab book including an AI Disclosure Statement

Assignment 5 - Submission
Opens: Monday, 25 January 2027, 12:00 AM
Due: Monday, 1 February 2027, 8:00 PM
Grading
Comprehensible presentation of your project (up to 15 points)
Comprehensible explanation of how and why your approach influences the retrieval results (up to 12 points)
Explanation of what else could have been done (up to 10 points)
Compliance with the presentation guidelines (e.g., numbering of slides) (1 point)
Active participation in the final workshop and in the discussion of all work presented (up to 2 points)
Bonus points: Additional points will be awarded to the top 3 teams based on the project leaderboard, ranks are determined using NDCG@100. (1st team: 5 points, 2nd team: 4 points, 3rd team: 3 points)