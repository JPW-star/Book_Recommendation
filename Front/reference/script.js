/**
 * 제공 코드
 */
// 기본 작가, 분류, 도서 데이터 (JavaScript Array)
const categories = categoryRawData;
const authors = authorRawData;
const books = bookRawData;

// 도서 ID 추가
books.forEach((book) => {
  book.id = crypto.randomUUID();
});

/* -------------------------------------------------------------------------- */
/* elements */
/* -------------------------------------------------------------------------- */
// 신규 도서 데이터 입력 요소
const newBookTitle = document.querySelector("#title-input");
const newBookAuthor = document.querySelector("#author-input");
const newBookCover = document.querySelector("#img-input");
const newBookDesc = document.querySelector("#desc-input");
const newBookCategory = document.querySelector("#category-input");
const newBookAddBtn = document.querySelector("#new-book-add-btn");
const newBookError = document.querySelector("#create-book-errors");

// 화면 전환 요소 - 네비게이션 버튼
const createBtn = document.querySelector("#create-nav");
const homeeBtn = document.querySelector("#home-nav");
const favoriteNavBtn = document.querySelector("#favorite-nav");
// 화면 전환 요소 - 화면 컨테이너
const homeContainer = document.querySelector("#home-container");
const createContainer = document.querySelector("#create-container");
const favoriteContainer = document.querySelector("#favorite-container");

// 도서 목록 영역 - home
const homeBookListRow = document.querySelector(
  "#home-container #book-list-row"
);
// 도서 목록 영역 - favorite
const favoriteBookListRow = document.querySelector(
  "#favorite-container #book-list-row"
);

// 검색 - 조건
const filters = document.querySelectorAll(".form-check-input");
// 검색 - 입력창
const searchBox = document.querySelector("#search-box");
// 검색 - 버튼
const searchBtn = document.querySelector("#search-btn");
// 검색 - 초기화
const resetBtn = document.querySelector("#search-reset");

// 도서 추가
// 필수 내역이 입력되지 않았을 경우 에러 메시지 표시
const errorList = newBookError.querySelectorAll("li");

// 즐겨찾기 도서
let favoriteList = [];
let favoriteBookList = [];

/* -------------------------------------------------------------------------- */
/* 도서 카드 렌더링 */
/* -------------------------------------------------------------------------- */
const bookRender = (books, bookListRow) => {
  books.forEach((book) => {
    const col = document.createElement("div");
    col.className = "col-12 col-md-6 col-lg-4 col-xxl-3 g-3";

    const card = document.createElement("div");
    card.className = `card`;

    const cardImg = document.createElement("img");
    cardImg.classList.add("card-img-top");
    cardImg.style.height = "350px";
    cardImg.style.objectFit = "cover";

    const cardBody = document.createElement("div");
    cardBody.classList.add("card-body");

    const cardTitle = document.createElement("h5");
    cardTitle.classList.add("card-title");
    cardTitle.textContent = book.title || "";

    const favoriteBtn = document.createElement("button");
    favoriteBtn.type = "button";
    favoriteBtn.className = "btn btn-primary btn-favorite";
    favoriteBtn.id = book.id;
    favoriteBtn.textContent = favoriteList.includes(book.id)
      ? "취소"
      : "즐겨찾기";

    // 즐겨찾기 버튼 클릭
    favoriteBtn.addEventListener("click", () => {
      const isFavorite = favoriteList.includes(book.id);

      if (isFavorite) {
        favoriteList = favoriteList.filter((id) => id !== book.id);
        favoriteBtn.textContent = "즐겨찾기";

        // 즐겨찾기 페이지에서 취소하면 카드 제거
        if (bookListRow === favoriteBookListRow) {
          card.remove();
        }

        // 즐겨찾기 모두 삭제 시 홈 화면 이동
        if (favoriteList.length === 0) {
          goHome();
        }
      } else {
        favoriteList.push(book.id);
        favoriteBtn.textContent = "취소";
      }
    });

    // 이미지 설정
    if (book.cover) {
      cardImg.setAttribute("src", book.cover);
      cardImg.setAttribute("alt", book.title);
    } else {
      cardImg.setAttribute("src", "stack-of-books.png");
      cardImg.setAttribute("alt", "사진 없음");
    }

    // 요소 조립
    cardBody.appendChild(cardTitle);
    cardBody.appendChild(favoriteBtn);
    card.appendChild(cardImg);
    card.appendChild(cardBody);
    col.appendChild(card);
    bookListRow.appendChild(col);
  });
};

/* -------------------------------------------------------------------------- */
/* 검색 필터링 */
/* -------------------------------------------------------------------------- */
let checkedFilter = null;
let filteredBooks = [];
const filterTheBook = (e) => {
  filteredBooks = [];
  const searchText = e.target.value;

  books.forEach((book) => {
    if (checkedFilter === "제목" && book.title.includes(searchText)) {
      filteredBooks.push(book);
    } else if (checkedFilter == "작가") {
      authors.forEach((author) => {
        if (author.name.includes(searchText) && book.authorId === author.id) {
          filteredBooks.push(book);
        }
      });
    } else {
      categories.forEach((category) => {
        if (
          category.name.includes(searchText) &&
          book.categoryId === category.id
        ) {
          filteredBooks.push(book);
        }
      });
    }
  });
};

/* -------------------------------------------------------------------------- */
/* Home 이동 */
/* -------------------------------------------------------------------------- */
const goHome = () => {
  createContainer.classList.add("d-none");
  homeContainer.classList.remove("d-none");
  favoriteContainer.classList.add("d-none");

  homeBookListRow.innerHTML = "";
  bookRender(books, homeBookListRow);
};

/* -------------------------------------------------------------------------- */
/* 새로운 도서 추가 */
/* -------------------------------------------------------------------------- */
const handleNewBookSubmit = (e) => {
  e.preventDefault();

  const newBook = {};
  let authorFlag = false;
  let categoryFlag = false;

  // 에러 초기화
  errorList.forEach((error) => {
    error.remove();
  });

  // 제목, 작가, 소개, 분류는 입력 필수
  // 제목
  if (newBookTitle.value === "") {
    appendError("제목 입력하세요.");
  } else {
    newBook.title = newBookTitle.value;
  }

  // 작가
  // 유효성 검사
  if (newBookAuthor.value === "") {
    appendError("작가 입력하세요.");
  }

  // 공백이 아니라면
  else {
    // 기존에 등록된 id인지 체크
    authors.forEach((author) => {
      if (author.name === newBookAuthor.value) {
        newBook.authorId = author.id;
        authorFlag = true;
      }
    });
    // 등록되지 않은 id라면 새로 생성
    if (!authorFlag) {
      const newAuthor = {};
      const newId = authors[authors.length - 1].id + 1;
      newAuthor.id = newId;
      newAuthor.name = newBookAuthor.value;
      authors.push(newAuthor);
      newBook.authorId = newId;
    }
  }

  // 설명
  if (newBookDesc.value === "") {
    appendError("내용 입력하세요.");
  } else {
    newBook.description = newBookDesc.value;
  }

  // 카테고리
  // 유효성 검사
  if (newBookCategory.value === "") {
    appendError("카테고리 입력하세요.");
  }
  // 공백이 아니라면
  else {
    // 기존에 등록된 id인지 체크
    categories.forEach((category) => {
      if (category.name === newBookCategory.value) {
        newBook.categoryId = category.id;
        categoryFlag = true;
      }
    });
    // 등록되지 않은 id라면 새로 생성
    if (!categoryFlag) {
      const newCategory = {};
      const newId = categories[categories.length - 1].id + 1;
      newCategory.id = newId;
      newCategory.name = newBookCategory.value;
      categories.push(newCategory);
      newBook.categoryId = newId;
    }
  }

  // 이미지
  // URL만 입력되어야 함
  if (!newBookCover.value.startsWith("http")) {
    newBook.cover = "";
  } else {
    newBook.cover = newBookCover.value;
  }

  // 최종 확인 - 필수는 무조건 채워져야 한다
  if (
    newBook.description !== undefined &&
    newBook.title !== undefined &&
    newBook.authorId !== undefined &&
    newBook.categoryId !== undefined
  ) {
    books.unshift(newBook);

    // 도서 추가 후 화면을 도서 목록 탭(home)으로 변경
    createContainer.classList.add("d-none");
    homeContainer.classList.remove("d-none");
    homeBookListRow.innerHTML = "";
    bookRender(books, homeBookListRow);
  }
};

/* -------------------------------------------------------------------------- */
/* 에러 메세지 생성 및 출력 */
/* -------------------------------------------------------------------------- */
const appendError = (message) => {
  const li = document.createElement("li");
  li.textContent = message;
  newBookError.appendChild(li);
};

/* -------------------------------------------------------------------------- */
/* 이벤트 리스너 */
/* -------------------------------------------------------------------------- */
// 검색 필터 선택 - input의 type이 radio이기 때문에 click이 아니라 input으로 해야한다.
filters.forEach((filter) => {
  filter.addEventListener("input", (e) => {
    checkedFilter = e.target.value;
  });
});

// 검색 실시간 필터링
// 필터(제목/작가/카테고리)를 선택하고 해당 필터에 맞는 책들을 찾는다.
// filteredBooks에 결과가 담기게 된다.
searchBox.addEventListener("input", filterTheBook);

// 검색 버튼
// 필터링 된 책들을 바탕으로 책 리스트를 렌더링한다.
searchBtn.addEventListener("click", (e) => {
  e.preventDefault();
  homeBookListRow.innerHTML = "";

  if (searchBox.value === "") {
    alert("검색어를 입력해주세요.");
    bookRender(books, homeBookListRow);
  } else {
    bookRender(filteredBooks, homeBookListRow);
  }
});

// 검색 초기화
resetBtn.addEventListener("click", () => {
  checkedFilter = "";
  homeBookListRow.innerHTML = "";
  bookRender(books, homeBookListRow);
});

// 화면 전환 - create
createBtn.addEventListener("click", () => {
  newBookTitle.value = "";
  newBookAuthor.value = "";
  newBookCover.value = "";
  newBookDesc.value = "";
  newBookCategory.value = "";

  createContainer.classList.remove("d-none");
  homeContainer.classList.add("d-none");
  favoriteContainer.classList.add("d-none");
});
// 화면 전환 - home
homeeBtn.addEventListener("click", () => {
  goHome();
});
// 화면 전화 - 즐겨찾기
favoriteNavBtn.addEventListener("click", () => {
  favoriteBookListRow.innerHTML = "";

  createContainer.classList.add("d-none");
  homeContainer.classList.add("d-none");
  favoriteContainer.classList.remove("d-none");

  favoriteBookList = [];
  favoriteBookList = books.filter((book) => favoriteList.includes(book.id));

  // 즐겨찾기에 추가한 책이 없을 경우
  // 적절한 안내 메세지 출력
  const noFavoriteBooksMessage = document.querySelector(".no-favorite-book");
  if (favoriteBookList.length === 0) {
    noFavoriteBooksMessage.textContent = "즐겨찾기에 추가한 책이 없습니다.";
  } else {
    noFavoriteBooksMessage.textContent = "";
    bookRender(favoriteBookList, favoriteBookListRow);
  }
});

// 신규 도서 등록
newBookAddBtn.addEventListener("click", handleNewBookSubmit);

/* -------------------------------------------------------------------------- */
/* 초기 렌더링 */
/* -------------------------------------------------------------------------- */
bookRender(books, homeBookListRow);
