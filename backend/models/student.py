from pydantic import BaseModel, ConfigDict, Field


class Student(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    education: str = Field(min_length=1, max_length=100)
    cgpa: float = Field(ge=0.0, le=10.0, allow_inf_nan=False)

    java_skill: int = Field(ge=0, le=10)
    python_skill: int = Field(ge=0, le=10)
    sql_skill: int = Field(ge=0, le=10)
    web_development_skill: int = Field(ge=0, le=10)
    data_analysis_skill: int = Field(ge=0, le=10)
    machine_learning_skill: int = Field(ge=0, le=10)
    database_management_skill: int = Field(ge=0, le=10)
    cloud_computing_skill: int = Field(ge=0, le=10)
    networking_cybersecurity_skill: int = Field(ge=0, le=10)
    ms_excel_skill: int = Field(ge=0, le=10)
    power_bi_skill: int = Field(ge=0, le=10)
    tableau_skill: int = Field(ge=0, le=10)
    statistics_skill: int = Field(ge=0, le=10)
    data_visualization_skill: int = Field(ge=0, le=10)

    c_skill: int = Field(default=0, ge=0, le=10)
    cpp_skill: int = Field(default=0, ge=0, le=10)
    dsa_skill: int = Field(default=0, ge=0, le=10)
    devops_skill: int = Field(default=0, ge=0, le=10)
    git_github_skill: int = Field(default=0, ge=0, le=10)

    problem_solving: int = Field(ge=0, le=10)
    analytical_thinking: int = Field(ge=0, le=10)
    logical_reasoning: int = Field(ge=0, le=10)
    communication: int = Field(ge=0, le=10)

    interest: str = Field(max_length=100)
    experience: str = Field(max_length=100)
