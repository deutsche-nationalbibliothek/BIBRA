from pydantic import BaseModel, ConfigDict, Field


class Person(BaseModel):
    """
    Structured representation of a person with separated name components and
    details.
    """

    model_config = ConfigDict(populate_by_name=True)

    first_name: str | None = Field(
        default=None,
        description="The first name of the person as presented in the publication.",
    )
    last_name: str | None = Field(
        default=None,
        description="The last name (family name) of the person as presented "
        "in the publication.",
    )

    @property
    def formatted_inverted(self) -> str | None:
        """Returns the format 'Last name, First name' including prefix if available."""
        if self.last_name and self.first_name:
            base = f"{self.last_name}, {self.first_name}"
            return f"{self.title_prefix} {base}" if self.title_prefix else base
        return self.last_name or self.first_name

    @property
    def formatted_natural(self) -> str | None:
        """Returns the format 'First name Last name' including prefix if available."""
        parts = [self.title_prefix, self.first_name, self.last_name, self.name_suffix]
        filtered = [p for p in parts if p]
        return " ".join(filtered) if filtered else None


class Version(BaseModel):
    """Response model for the root endpoint."""

    version: str = Field(
        ..., description="Current BIBRA version string", examples=["0.1.0"]
    )
    message: str = Field(
        ..., description="Welcome message", examples=["Welcome to BIBRA API v0"]
    )


class ProjectInfo(BaseModel):
    """Summary information for a single configured project."""

    id: str = Field(..., description="Project identifier", examples=["my_project"])
    name: str = Field(
        ..., description="Human-readable project name", examples=["My Project"]
    )
    description: str = Field(
        ...,
        description="Short description of the project",
        examples=["Project using dummy backend"],
    )


class Projects(BaseModel):
    """Response model for the list-projects endpoint."""

    projects: list[ProjectInfo] = Field(..., description="List of configured projects")


class PublicationMetadata(BaseModel):
    """Response model for publication metadata extraction."""

    model_config = ConfigDict(populate_by_name=True)

    # Title information
    title: str | None = Field(
        default=None,
        description="The main title of the work as presented on the title page. "
        "Extract the principal title, excluding the subtitle and other bibliographic "
        "information. Preserve the source language. "
        "Return null if the title cannot be determined.",
    )
    subtitle: str | None = Field(
        default=None,
        description="The secondary title element that qualifies, explains, or "
        "further specifies the main title. It is part of the formal title, "
        "not merely descriptive text. Preserve the source language. "
        "Return null if no subtitle is present.",
    )
    original_title: str | None = Field(
        default=None,
        description="The title of the original work in its original language, "
        "when the publication is a translation. "
        "Extract the original title only when it is explicitly stated "
        "in the publication. Do not infer it from external knowledge. "
        "Preserve the source language. "
        "Return null if no original title can be determined.",
    )

    # Creators and contributors (Structured)
    creator: Person | None = Field(
        default=None,
        description="The person primarily responsible for the intellectual or "
        "artistic creation of the work. Extract their name components separately "
        "as presented in the publication. "
        "Preserve the source language and original spelling. "
        "Return null if no primary individual creator can be determined.",
    )
    additional_creators: list[Person] = Field(
        default_factory=list,
        description="People explicitly credited with additional intellectual or "
        "artistic contributions to the work other than the primary creator, "
        "such as translators, editors, or illustrators. "
        "Extract each person's name components separately. "
        "Preserve the source language. "
        "Return an empty list if no additional creators can be identified.",
    )

    corporate_body: str | None = Field(
        default=None,
        description="The name of the corporate body primarily responsible "
        "for the intellectual or artistic creation of the work, "
        "such as a university, government agency, or association. "
        "Extract its name as presented in the publication. "
        "Preserve the source language. "
        "Return null if no primary corporate body can be determined.",
    )
    additional_corporate_bodies: list[str] = Field(
        default_factory=list,
        description="Additional corporate bodies explicitly credited with "
        "intellectual or artistic responsibility for the work, other than the "
        "primary creative responsibility. Extract each corporate body's name "
        "separately. Preserve the source language. "
        "Return an empty list if no other corporate bodies can be identified.",
    )

    # Identifiers
    p_isbn: list[str] = Field(
        default_factory=list,
        description="The ISBN or ISBNs explicitly assigned to the printed edition "
        "represented by the publication. Extract each ISBN exactly as printed, "
        "normalizing only formatting such as spaces or hyphens. "
        "Return an empty list if no print ISBN can be determined.",
    )

    # Publication details
    language_publication: str | None = Field(
        default=None,
        description="The language in which the publication is presented. "
        "Return null if unknown.",
    )
    year: str | None = Field(
        default=None,
        description="The year in which the publication was published. "
        "If no publication year is stated but a copyright year is available, "
        "return the copyright year in square brackets, for example [2024]. "
        "Return null if no year can be determined.",
    )
    publication_place: list[str] = Field(
        default_factory=list,
        description="The place of publication, typically a city or town associated "
        "with the publisher. Extract the place as presented in the publication. "
        "Preserve the source language. "
        "Return an empty list if no publication place can be determined.",
    )
    publisher: str | None = Field(
        default=None,
        description="The publishing entity responsible for publishing the specific "
        "publication. Prefer the publisher name as presented on the title page. "
        "Preserve the source language and letter case. "
        "Return null if no publisher can be determined.",
    )
    edition: str | None = Field(
        default=None,
        description="The edition statement identifying the specific edition of the "
        "work. Extract the edition as presented in the publication. "
        "Preserve the source language. "
        "Return null if no edition statement is given.",
    )
    page_extent: str | None = Field(
        default=None,
        description="The pagination or page extent of the specific publication, "
        "as stated in the publication. "
        "Preserve complex pagination statements when necessary, "
        "for example 'xii, 245 Seiten'. "
        "Return null if the page extent cannot be determined.",
    )


# Extraction template matching NuExtract expectations with nested Person structure
NUEXTRACT_TEMPLATE = {
    "title": "string",
    "subtitle": "string",
    "original_title": "string",
    "creator": {
        "first_name": "string",
        "last_name": "string"
    },
    "additional_creators": [
        {
            "first_name": "string",
            "last_name": "string",
        }
    ],
    "corporate_body": "string",
    "additional_corporate_bodies": ["string"],
    "p_isbn": ["string"],
    "language_publication": "language",
    "year": "date",
    "publication_place": ["string"],
    "publisher": "string",
    "edition": "string",
    "page_extent": "string",
}
